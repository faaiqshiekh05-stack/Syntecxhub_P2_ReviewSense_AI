import os

import requests
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(dotenv_path=Path(__file__).with_name(".env"))

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").strip().lower() or "openai"
LLM_API_KEY = os.getenv("LLM_API_KEY", "").strip()
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "").strip()


class AIUnavailable(Exception):
    """Raised when the configured AI service cannot answer a request."""


def ask_llm(system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
    if not LLM_API_KEY:
        raise AIUnavailable("AI is not configured. Add LLM_API_KEY to backend/.env.")

    if LLM_BASE_URL:
        endpoint = LLM_BASE_URL.rstrip("/")
        if not endpoint.endswith("/chat/completions"):
            endpoint += "/chat/completions"
    elif LLM_PROVIDER == "openai":
        endpoint = "https://api.openai.com/v1/chat/completions"
    else:
        raise AIUnavailable("Set LLM_BASE_URL for this OpenAI-compatible provider.")

    try:
        response = requests.post(
            endpoint,
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json={
                "model": LLM_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": temperature,
            },
            timeout=30,
        )
        response.raise_for_status()
        answer = response.json()["choices"][0]["message"]["content"]
        if not isinstance(answer, str) or not answer.strip():
            raise AIUnavailable("The AI service returned an empty response.")
        return answer.strip()
    except AIUnavailable:
        raise
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exc:
        raise AIUnavailable("The AI service request failed.") from exc
