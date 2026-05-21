from __future__ import annotations

from typing import Protocol


class LLMClient(Protocol):
    def summarize(self, prompt: str) -> dict:
        ...

