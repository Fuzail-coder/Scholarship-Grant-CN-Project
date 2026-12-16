"""
Student FAQ chatbot (Phase 2).

How it works (retrieval, not generation):
  1. app/faq.json holds the answers and several example questions for each one.
  2. At startup a small Hugging Face model (sentence-transformers/all-MiniLM-L6-v2,
     about 90 MB, runs on CPU) turns every example question into a vector
     ("embedding") that captures its meaning.
  3. When a student asks something, their question is turned into a vector too,
     and we pick the FAQ whose example question is closest (cosine similarity).
  4. If nothing is close enough, the bot says it doesn't know and suggests
     the nearest topics, instead of making something up.

Because the bot only ever returns answers written in faq.json, it never invents
wrong information about fees or deadlines (a generative model like GPT could).

If the model or the sentence-transformers library is missing, the bot still works
with a simple word-overlap matcher, so the rest of the API never breaks.

Phase 2 admin dashboard: admins can add their own questions and answers. Those are
stored in the chatbot_faq table and used together with faq.json. Every worker
process checks a small "version" of the FAQs before answering and rebuilds its
list when an admin changed something, so new answers work at once, no restart.
The model itself is loaded only once per process and reused.
"""
import json
import logging
import os
import re
import threading
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.responses import ok

from app.database import SessionLocal

logger = logging.getLogger("uvicorn.error")
router = APIRouter(prefix="/chat", tags=["chatbot"])

BASE_DIR = Path(__file__).resolve().parent.parent          # CN_Project/
FAQ_FILE = Path(__file__).resolve().parent / "faq.json"

# Local folder made by download_model.py. If it is not there, the Hugging Face
# name is used and the model is downloaded on first start (needs internet).
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MODEL_DIR = Path(os.getenv("CHATBOT_MODEL_DIR", "models/all-MiniLM-L6-v2"))
if not MODEL_DIR.is_absolute():
    MODEL_DIR = BASE_DIR / MODEL_DIR

# Similarity needed to answer (0..1). Below SUGGEST_AT the bot gives up.
ANSWER_AT = float(os.getenv("CHATBOT_ANSWER_AT", "0.60"))
SUGGEST_AT = float(os.getenv("CHATBOT_SUGGEST_AT", "0.40"))
# The word-overlap fallback gives lower scores, so it has its own limits.
KEYWORD_ANSWER_AT = 0.35
KEYWORD_SUGGEST_AT = 0.15


class ChatQuestion(BaseModel):
    message: str = Field(min_length=1, max_length=300)


# ---------- Loading ----------
class FaqBot:
    def __init__(self, fallback: str, faqs: list, model=None):
        self.fallback = fallback
        self.faqs = faqs
        # One row per example question, remembering which FAQ it belongs to.
        self.examples = [(i, q) for i, faq in enumerate(self.faqs) for q in faq["questions"]]
        self.model = model
        self.vectors = None
        self.mode = "keyword"
        if model is not None and self.examples:
            self.vectors = model.encode([q for _, q in self.examples], normalize_embeddings=True)
            self.mode = "embedding"


    # ---------- Scoring ----------
    def _scores_embedding(self, text: str) -> list:
        query = self.model.encode([text], normalize_embeddings=True)[0]
        # Vectors are normalised, so the dot product is the cosine similarity.
        return [float(v) for v in self.vectors @ query]

    def _scores_keyword(self, text: str) -> list:
        query = _words(text)
        scores = []
        for _, example in self.examples:
            words = _words(example)
            union = query | words
            scores.append(len(query & words) / len(union) if union else 0.0)
        return scores

    # ---------- Public ----------
    def ask(self, text: str) -> dict:
        text = text.strip()
        if self.mode == "embedding":
            scores = self._scores_embedding(text)
            answer_at, suggest_at = ANSWER_AT, SUGGEST_AT
        else:
            scores = self._scores_keyword(text)
            answer_at, suggest_at = KEYWORD_ANSWER_AT, KEYWORD_SUGGEST_AT

        # Best score for each FAQ (an FAQ has several example questions).
        best = {}
        for (faq_index, _), score in zip(self.examples, scores):
            if score > best.get(faq_index, -1.0):
                best[faq_index] = score
        ranked = sorted(best.items(), key=lambda item: item[1], reverse=True)
        top_index, top_score = ranked[0]

        if top_score >= answer_at:
            faq = self.faqs[top_index]
            return {
                "answer": faq["answer"],
                "matched": faq["questions"][0],
                "score": round(top_score, 3),
                "suggestions": [],
                "mode": self.mode,
            }

        suggestions = [self.faqs[i]["questions"][0] for i, s in ranked[:3] if s >= suggest_at]
        return {
            "answer": self.fallback,
            "matched": None,
            "score": round(top_score, 3),
            "suggestions": suggestions,
            "mode": self.mode,
        }


STOP_WORDS = {
    "a", "an", "the", "i", "we", "my", "our", "me", "you", "is", "are", "am", "do",
    "does", "did", "can", "could", "will", "would", "to", "of", "for", "in", "on",
    "and", "or", "if", "it", "be", "after", "what", "how", "there", "this", "that",
}


def _words(text: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP_WORDS}


_model = None            # the Hugging Face model, loaded once per process
_model_tried = False


def _load_model():
    global _model, _model_tried
    if _model_tried:
        return _model
    _model_tried = True
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        logger.warning("chatbot: sentence-transformers not installed, using keyword matching")
        return None
    source = str(MODEL_DIR) if MODEL_DIR.is_dir() else MODEL_NAME
    try:
        _model = SentenceTransformer(source, device="cpu")
        logger.info("chatbot: loaded model from %s", source)
    except Exception:
        logger.exception("chatbot: could not load model %s, using keyword matching", source)
        _model = None
    return _model


# ---------- Where the FAQs come from ----------
def read_builtin() -> dict:
    """The FAQs that ship with the code (app/faq.json)."""
    return json.loads(FAQ_FILE.read_text(encoding="utf-8"))


def split_questions(text: str) -> list:
    return [line.strip() for line in text.splitlines() if line.strip()]


def read_admin_faqs() -> tuple:
    """(version, faqs) for the questions admins added. Empty if the table is missing."""
    from app.models import ChatbotFaq  # here, so a missing table never breaks the import

    db = SessionLocal()
    try:
        rows = db.query(ChatbotFaq).order_by(ChatbotFaq.faq_id).all()
    except Exception:
        logger.warning("chatbot: chatbot_faq table not found, run phase2_admin_migration.sql")
        db.rollback()
        return ("no-table",), []
    finally:
        db.close()
    faqs = [
        {"id": f"admin-{r.faq_id}", "answer": r.answer, "questions": split_questions(r.questions)}
        for r in rows
    ]
    version = tuple((r.faq_id, r.updated_at.isoformat()) for r in rows)
    return version, faqs


# The bot is rebuilt only when faq.json or the admins' FAQs changed.
_bot = None
_bot_version = None
_lock = threading.Lock()


def get_bot() -> FaqBot:
    global _bot, _bot_version
    admin_version, admin_faqs = read_admin_faqs()
    version = (FAQ_FILE.stat().st_mtime, admin_version)
    if _bot is None or version != _bot_version:
        with _lock:
            if _bot is None or version != _bot_version:
                data = read_builtin()
                faqs = data["faqs"] + admin_faqs
                _bot = FaqBot(data["fallback"], faqs, _load_model())
                _bot_version = version
                logger.info("chatbot: %d FAQs (%d added by admins), %d example questions, mode=%s",
                            len(faqs), len(admin_faqs), len(_bot.examples), _bot.mode)
    return _bot


# ---------- Routes (public: applicants ask before they log in) ----------
@router.post("")
def ask(payload: ChatQuestion):
    return ok(get_bot().ask(payload.message))


@router.get("/topics")
def topics():
    """A few starter questions the chat window shows as buttons."""
    return ok([faq["questions"][0] for faq in get_bot().faqs[:4]])
