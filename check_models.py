import os
import sys

from dotenv import load_dotenv
from google import genai

load_dotenv()
key = (os.getenv("GEMINI_API_KEY") or "").strip()
print("API key found:", bool(key), "| length:", len(key))
if not key:
    print("PROBLEM: no key. Check that .env exists in this folder and has GEMINI_API_KEY=your_key (no quotes).")
    sys.exit()

client = genai.Client(api_key=key)

print("\nModels your key can use for generateContent:")
usable = []
try:
    for m in client.models.list():
        name = m.name.replace("models/", "")
        actions = getattr(m, "supported_actions", None) or []
        if "generateContent" in actions:
            usable.append(name)
            print(" -", name)
except Exception as e:
    print("PROBLEM listing models:", str(e)[:300])
    sys.exit()

print("\nTesting a tiny request on each flash model...\n")
tests = [n for n in usable if "flash" in n and not any(x in n for x in ("image", "tts", "live", "audio"))][:8]
for name in tests:
    try:
        r = client.models.generate_content(model=name, contents="Reply with the single word: ok")
        print(f"[WORKS] {name}  ->  {r.text.strip()[:30]}")
    except Exception as e:
        print(f"[FAIL ] {name}  ->  {str(e)[:160]}")