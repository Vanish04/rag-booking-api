from typing import Any

import httpx


class LLMClient:
    """Any OpenAI-compatible chat endpoint (Groq by default)."""

    def __init__(self, http: httpx.AsyncClient, model: str) -> None:
        self.http, self.model = http, model

    async def complete(self, messages: list[dict[str, str]], *, json_mode: bool = False) -> str:
        body: dict[str, Any] = {"model": self.model, "messages": messages, "temperature": 0}
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        response = await self.http.post("chat/completions", json=body)
        response.raise_for_status()
        return str(response.json()["choices"][0]["message"]["content"])
