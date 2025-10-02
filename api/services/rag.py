import os
from typing import List, Tuple
import chromadb
from chromadb.config import Settings
import google.generativeai as genai
from dotenv import load_dotenv
from itertools import islice

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise RuntimeError("Falta GOOGLE_API_KEY en .env")

genai.configure(api_key=GOOGLE_API_KEY)

CHROMA_PATH = os.getenv("CHROMA_PATH", ".chroma")
TOP_K = int(os.getenv("TOP_K", "6"))

_client = chromadb.PersistentClient(path=CHROMA_PATH, settings=Settings(allow_reset=True))
_collection = _client.get_or_create_collection(name="policies")

def embed_query(text: str) -> List[float]:
    r = genai.embed_content(model="models/text-embedding-004", content=text)
    return r["embedding"]

def search(query: str, k: int = TOP_K):
    qv = embed_query(query)
    res = _collection.query(
        query_embeddings=[qv],
        n_results=max(k, 8),
        include=["documents", "metadatas", "distances"]
    )
    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    dists = (res.get("distances") or [[]])[0]

    if not docs:
        return "", []
    
    k_eff = min(k, len(docs), len(metas), len(dists))

    context_parts = []
    citations = []

    for idx, (doc, meta, dist) in enumerate(zip(docs, metas, dists), k_eff):
        chunk_id = meta.get("chunk_id", f"c{idx}")
        source = meta.get("source", "unknown")
        score = 1.0 - float(dist)
        context_parts.append(f"[source:{source} id:{chunk_id} score:{score:.3f}]\n{doc}")
        citations.append({
            "source": source,
            "chunk_id": chunk_id,
            "score": score,
            "text": doc[:240]
        })
    return "\n\n".join(context_parts), citations
