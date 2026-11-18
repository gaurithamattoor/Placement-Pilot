import json
import os
import time
from functools import lru_cache

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# If GEMINI_MODEL is set in .env, that model is tried first.
# The models below are the ones confirmed working for this project's key.
_custom = (os.getenv("GEMINI_MODEL") or "").strip()
MODELS = ([_custom] if _custom else []) + [
    "gemini-3.5-flash",
    "gemini-3.6-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
]
MODELS = list(dict.fromkeys(MODELS))  # remove duplicates, keep order

RETRYABLE = (
    "503", "UNAVAILABLE", "429", "RESOURCE_EXHAUSTED", "500", "INTERNAL",
    "504", "DEADLINE", "TIMEOUT", "TIMED OUT", "OVERLOADED", "CONNECTION",
)
DEAD_MODEL = ("404", "NOT_FOUND", "NOT FOUND", "PERMISSION_DENIED")
AUTH_PROBLEMS = ("API_KEY_INVALID", "UNAUTHENTICATED", "API KEY NOT VALID")
SKIP_WORDS = (
    "image", "tts", "live", "audio", "embedding", "exp", "vision",
    "robotics", "computer", "omni", "preview", "gemma", "antigravity", "deep-research",
)


def _get_api_key():
    key = os.getenv("GEMINI_API_KEY")
    if key:
        return key.strip()
    try:
        import streamlit as st
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return None


@lru_cache(maxsize=1)
def get_client():
    key = _get_api_key()
    if not key:
        raise RuntimeError("GEMINI_API_KEY not found. Check your .env file or Streamlit secrets.")
    return genai.Client(
        api_key=key,
        http_options=types.HttpOptions(timeout=90_000),
    )


def _thinking_config(model: str):
    """Reduce 'thinking' so answers come back faster. Returns None if not applicable."""
    try:
        if model.startswith("gemini-2.5") and "pro" not in model:
            return types.ThinkingConfig(thinking_budget=0)
        if model.startswith("gemini-3") and "pro" not in model:
            return types.ThinkingConfig(thinking_level="LOW")
    except Exception:
        return None
    return None


def _config(model: str, thinking_off: bool):
    kwargs = dict(response_mime_type="application/json")
    if thinking_off:
        tc = _thinking_config(model)
        if tc is not None:
            kwargs["thinking_config"] = tc
    return types.GenerateContentConfig(**kwargs)


def _discover():
    """Ask Google which flash models this API key can really use."""
    try:
        found = []
        for m in get_client().models.list():
            name = (getattr(m, "name", "") or "").replace("models/", "")
            actions = getattr(m, "supported_actions", None) or []
            if "flash" in name and "generateContent" in actions:
                if not any(bad in name for bad in SKIP_WORDS):
                    found.append(name)
        found.sort(reverse=True)
        return found[:5]
    except Exception:
        return []


def _parse_json(text):
    text = (text or "").strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
        text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end != -1:
            return json.loads(text[start:end + 1])
        raise


def call_llm_json(prompt: str, rounds: int = 3) -> dict:
    """Send a prompt to Gemini and return a Python dict. Retries, falls back, reports real errors."""
    client = get_client()
    models = list(MODELS)
    dead = set()
    errors = {}
    discovered = False
    rnd = 0

    while rnd < rounds:
        for model in list(models):
            if model in dead:
                continue
            for thinking_off in (True, False):
                try:
                    response = client.models.generate_content(
                        model=model,
                        contents=prompt,
                        config=_config(model, thinking_off),
                    )
                    return _parse_json(response.text)
                except json.JSONDecodeError as e:
                    errors[model] = f"model returned invalid JSON ({e})"
                    break
                except Exception as e:
                    text = str(e)
                    up = text.upper()
                    errors[model] = text[:220]
                    if any(k in up for k in AUTH_PROBLEMS):
                        raise RuntimeError(
                            "Your Gemini API key was rejected. Check GEMINI_API_KEY in your .env file."
                        ) from e
                    if any(k in up for k in DEAD_MODEL):
                        dead.add(model)  # this model name does not work for this key
                        break
                    if any(k in up for k in RETRYABLE):
                        break  # temporary problem: try the next model, retry later
                    if thinking_off and _thinking_config(model) is not None:
                        continue  # maybe the thinking setting was rejected: retry without it
                    dead.add(model)
                    break

        alive = [m for m in models if m not in dead]
        if not alive and not discovered:
            discovered = True
            models.extend(m for m in _discover() if m not in models)
            if [m for m in models if m not in dead]:
                continue  # try the newly discovered models right away
        if not [m for m in models if m not in dead]:
            break
        rnd += 1
        if rnd < rounds:
            time.sleep(2 * rnd)

    details = " | ".join(f"{m}: {err}" for m, err in errors.items()) or "no details"
    raise RuntimeError(f"Could not get a response from Gemini. Details: {details}")