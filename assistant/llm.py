import requests
from django.conf import settings


class LLMUnavailable(Exception):
    pass


def ask_llm(prompt):
    try:
        response = requests.post(
            f'{settings.OLLAMA_URL}/api/generate',
            json={'model': settings.OLLAMA_MODEL, 'prompt': prompt, 'stream': False},
            timeout=settings.OLLAMA_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()['response'].strip()
    except (requests.RequestException, KeyError, ValueError) as exc:
        raise LLMUnavailable(str(exc)) from exc
