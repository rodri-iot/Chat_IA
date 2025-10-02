from fastapi import FastAPI
from api.routers.chat import router as chat_router

app = FastAPI(title="Claims RAG – Gemini")
app.include_router(chat_router)

@app.get("/health")
def health():
    return {"ok": True}
