from __future__ import annotations


class OllamaClient:
    """Connector stub for a future local Ollama-backed summarizer."""

    def __init__(self, base_url: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model

    def summarize(self, prompt: str) -> dict:
        return {
            "status": "not_implemented",
            "reason": "MVP uses deterministic mock AI; Ollama adapter is intentionally stubbed.",
            "model": self.model,
            "prompt_length": len(prompt),
        }

