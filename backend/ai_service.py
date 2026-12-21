import math
import os
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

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


def _retry_delay(response: requests.Response, fallback: float) -> float:
    retry_after = response.headers.get("Retry-After")
    if retry_after:
        try:
            delay = float(retry_after)
        except ValueError:
            try:
                retry_time = parsedate_to_datetime(retry_after)
                if retry_time.tzinfo is None:
                    retry_time = retry_time.replace(tzinfo=timezone.utc)
                delay = (retry_time - datetime.now(timezone.utc)).total_seconds()
            except (TypeError, ValueError, OverflowError):
                delay = fallback
    else:
        delay = fallback
    if not math.isfinite(delay):
        delay = fallback
    return min(max(delay, 0), 10)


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

    retry_delays = (2, 5)
    for attempt in range(len(retry_delays) + 1):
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
                timeout=60,
            )
            response.raise_for_status()
            answer = response.json()["choices"][0]["message"]["content"]
            if not isinstance(answer, str) or not answer.strip():
                raise AIUnavailable("The AI service returned an empty response.")
            return answer.strip()
        except requests.Timeout as exc:
            raise AIUnavailable("The AI service timed out. Try again.") from exc
        except requests.HTTPError as exc:
            response = exc.response
            status_code = response.status_code if response is not None else None
            response_body = response.text.casefold() if response is not None else ""

            if status_code == 429 or (
                status_code is not None and 500 <= status_code <= 599
            ):
                if attempt < len(retry_delays):
                    fallback = retry_delays[attempt]
                    time.sleep(_retry_delay(response, fallback))
                    continue
                if status_code == 429:
                    raise AIUnavailable(
                        "The AI service is rate limited. Wait a minute and try again."
                    ) from exc
                raise AIUnavailable("The AI service request failed.") from exc

            if status_code in (401, 403):
                raise AIUnavailable(
                    "The AI key was rejected. Check LLM_API_KEY in backend/.env."
                ) from exc
            if status_code == 404 or "model_not_found" in response_body:
                raise AIUnavailable(
                    "The AI model name was not found. Check LLM_MODEL in backend/.env."
                ) from exc
            raise AIUnavailable("The AI service request failed.") from exc
        except AIUnavailable:
            raise
        except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exc:
            raise AIUnavailable("The AI service request failed.") from exc

    raise AIUnavailable("The AI service request failed.")
