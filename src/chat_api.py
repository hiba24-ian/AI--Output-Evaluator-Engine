"""Opt-in OpenAI-compatible chat adapter; no network calls on import."""
import json
from urllib.request import Request, urlopen
from urllib.error import URLError


class ChatAPIProvider:
    """Implement OutputProvider with an explicitly configured endpoint."""

    def __init__(self, endpoint: str, model: str, api_key: str,
                 timeout: float = 30, transport=None):
        if not endpoint.startswith("https://"):
            raise ValueError("An HTTPS endpoint is required.")
        if not model.strip() or not api_key.strip() or timeout <= 0:
            raise ValueError("Model, API key and positive timeout are required.")
        self._endpoint = endpoint
        self._model = model
        self._key = api_key
        self._timeout = timeout
        self._transport = transport or urlopen

    def generate(self, prompt: str) -> str:
        payload = {"model": self._model,
                   "messages": [{"role": "user", "content": prompt}]}
        request = Request(
            self._endpoint, data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": "Bearer " + self._key,
                     "Content-Type": "application/json"}, method="POST")
        try:
            with self._transport(request, timeout=self._timeout) as response:
                data = json.load(response)
            output = data["choices"][0]["message"]["content"]
            if not isinstance(output, str) or not output.strip():
                raise ValueError("Empty or invalid output")
            return output
        except (URLError, OSError, ValueError, KeyError, IndexError, TypeError):
            raise ValueError("Chat API request failed or returned invalid output.") from None
