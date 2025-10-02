import os, sys, glob, re
from typing import List
import chromadb
from chromadb.config import Settings
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise RuntimeError("Falta GOOGLE_API_KEY en .env")

genai.configure(api_key=GOOGLE_API_KEY)

CHROMA_PATH = os.getenv("CHROMA_PATH", ".chroma")

def chunk_text(text: str, max_chars: int = 1200, overlap: int = 150):
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + max_chars)
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(0, end - overlap)
    return chunks

def extract_vigencia(text: str):
    m = re.search(r"Vigencia:\s*(\d{4}-\d{2}-\d{2})\s*a\s*(\d{4}-\d{2}-\d{2})", text)
    if m: return m.group(1), m.group(2)
    return None, None

def embed_texts(texts: List[str]) -> List[List[float]]:
    vecs = []
    for t in texts:
        r = genai.embed_content(model="models/text-embedding-004", content=t)
        vecs.append(r["embedding"])
    return vecs

def main(data_dir: str):
    client = chromadb.PersistentClient(path=CHROMA_PATH, settings=Settings(allow_reset=True))
    col = client.get_or_create_collection(name="policies")

    files = glob.glob(os.path.join(data_dir, "**", "*.md"), recursive=True)
    ids, docs, metas = [], [], []

    for path in files:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        vfrom, vto = extract_vigencia(text)
        for i, ch in enumerate(chunk_text(text)):
            cid = f"{os.path.basename(path)}::c{i:03d}"
            ids.append(cid); docs.append(ch)
            metas.append({
                "source": os.path.basename(path),
                "chunk_id": cid,
                "valid_from": vfrom or "1900-01-01",
                "valid_to": vto or "9999-12-31",
            })

    embs = embed_texts(docs)
    col.add(ids=ids, documents=docs, embeddings=embs, metadatas=metas)
    print(f"Ingestados {len(ids)} chunks de {len(files)} archivo(s)")

if __name__ == "__main__":
    data_dir = sys.argv[1] if len(sys.argv) > 1 else "data/policies"
    main(data_dir)
