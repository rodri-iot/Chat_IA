import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
MODEL_NAME = os.getenv("GENAI_MODEL", "models/gemini-2.5-flash-lite")

if not GOOGLE_API_KEY:
    raise RuntimeError("Falta GOOGLE_API_KEY en .env")

genai.configure(api_key=GOOGLE_API_KEY)

class LLM:
    def __init__(self, model: str = MODEL_NAME):
        self.model = genai.GenerativeModel(model_name=model)

    def generate_text(self, prompt: str) -> str:
        resp = self.model.generate_content(prompt)
        return resp.text or ""

    def generate_json(self, prompt: str) -> str:
        resp = self.model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return resp.text or "{}"