"""A tiny HTTP client for Ollama's chat endpoint.

We call `requests` directly instead of hiding everything behind a library.
That way you can see exactly what is sent to the model and what comes back.

Ollama exposes a local web server (by default http://localhost:11434).
The endpoint we use is POST /api/chat.
"""

from __future__ import annotations

from typing import Any

import requests


class OllamaError(RuntimeError):
    """Raised when Ollama is unreachable or returns something unexpected."""


class OllamaClient:
    """One small object that knows how to talk to one Ollama model."""

    def __init__(
        self,
        host: str,
        model: str,
        temperature: float = 0.2,
        timeout: int = 180,
    ) -> None:
        self.host = host.rstrip("/")
        self.model = model
        self.temperature = temperature
        self.timeout = timeout

    # ------------------------------------------------------------------
    # Health checks
    # ------------------------------------------------------------------
    def is_available(self) -> bool:
        """Return True if Ollama answers, False if it is not running."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            return response.ok
        except requests.RequestException:
            return False

    def list_models(self) -> list[str]:
        """Return the names of models installed in Ollama."""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=10)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise OllamaError(
                f"Could not reach Ollama at {self.host}. "
                "Start it with `ollama serve` (or open the Ollama app)."
            ) from exc

        data = response.json()
        return [model["name"] for model in data.get("models", [])]

    # ------------------------------------------------------------------
    # The one call that matters
    # ------------------------------------------------------------------
    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Send a conversation to the model and return its reply message.

        `messages` is the full conversation so far. Each item looks like:
            {"role": "system" | "user" | "assistant" | "tool", "content": "..."}

        `tools` is a list of JSON-schema descriptions of functions the model
        is allowed to ask for. If you leave it out, the model can only chat.

        The returned dict is the assistant message, for example:
            {"role": "assistant", "content": "The answer is 391."}
        or, when it wants a tool:
            {"role": "assistant", "content": "",
             "tool_calls": [{"function": {"name": "calculator",
                                          "arguments": {"expression": "17*23"}}}]}
        """
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "stream": False,  # we want one complete answer, not a token stream
            "options": {"temperature": self.temperature},
        }
        if tools:
            payload["tools"] = tools

        try:
            response = requests.post(
                f"{self.host}/api/chat",
                json=payload,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise OllamaError(
                f"Could not reach Ollama at {self.host}. "
                "Is the Ollama app (or `ollama serve`) running?"
            ) from exc

        if response.status_code != 200:
            detail = response.text.strip() or "no details"
            raise OllamaError(
                f"Ollama returned HTTP {response.status_code} for model "
                f"'{self.model}': {detail}"
            )

        data = response.json()
        message = data.get("message")
        if not isinstance(message, dict):
            raise OllamaError(f"Unexpected response shape from Ollama: {data}")
        return message
