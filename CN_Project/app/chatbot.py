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
    def __init__(self):
        data = json.loads(FAQ_FILE.read_text(encoding="utf-8"))
        self.fallback = data["fallback"]
        self.faqs = data["faqs"]
        # One row per example question, remembering which FAQ it belongs to.
        self.examples = [(i, q) for i, faq in enumerate(self.faqs) for q in faq["questions"]]
        self.model = None
        self.vectors = None
        self.mode = "keyword"
        self._load_model()

    def _load_model(self):
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            logger.warning("chatbot: sentence-transformers not installed, using keyword matching")
            return
        source = str(MODEL_DIR) if MODEL_DIR.is_dir() else MODEL_NAME
        try:
            self.model = SentenceTransformer(source, device="cpu")
            self.vectors = self.model.encode(
                [q for _, q in self.examples], normalize_embeddings=True
            )
            self.mode = "embedding"
            logger.info("chatbot: loaded model from %s (%d example questions)", source, len(self.examples))
        except Exception:
            logger.exception("chatbot: could not load model %s, using keyword matching", source)
            self.model = None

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


# The model is loaded once per worker process, the first time it is needed.
_bot = None
_lock = threading.Lock()


def get_bot() -> FaqBot:
    global _bot
    if _bot is None:
        with _lock:
            if _bot is None:
                _bot = FaqBot()
    return _bot


# ---------- Routes (public: applicants ask before they log in) ----------
@router.post("")
def ask(payload: ChatQuestion):
    return ok(get_bot().ask(payload.message))


@router.get("/topics")
def topics():
    """A few starter questions the chat window shows as buttons."""
    return ok([faq["questions"][0] for faq in get_bot().faqs[:4]])
