import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
assert api_key, "Falta GOOGLE_API_KEY"
genai.configure(api_key=api_key)

models = genai.list_models()
usable = []
for m in models:
    methods = getattr(m, "supported_generation_methods", set())
    name = getattr(m, "name", "")
    if "generateContent" in methods:
        usable.append(name)
        print(f"[OK] {name} -> {methods}")
    else:
        print(f"[..] {name} -> {methods}")

print("\nElegibles para generateContent:")
for n in usable:
    print(" -", n)
