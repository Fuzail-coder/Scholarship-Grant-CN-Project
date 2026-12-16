"""
Download the chatbot model from Hugging Face into CN_Project/models/.

Run once on a PC with internet:   python download_model.py
Then copy the models/ folder to the VM (the VM itself does not need internet):
  scp -r models granttrack@192.168.34.20:/opt/granttrack/CN_Project/
"""
from pathlib import Path

from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
target = Path(__file__).resolve().parent / "models" / "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME, device="cpu")
model.save(str(target))
print("Saved to", target)

# Quick check that it works
vectors = model.encode(["How long does the process take?"], normalize_embeddings=True)
print("OK, vector length:", vectors.shape[1])
