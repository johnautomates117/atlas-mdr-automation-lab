from __future__ import annotations


class CloudLLMClient:
    """Cloud connector stub. MVP never sends data without explicit confirmation."""

    def summarize(self, prompt: str) -> dict:
        return {
            "status": "blocked",
            "reason": "Cloud LLM calls are disabled in the MVP.",
            "prompt_length": len(prompt),
        }

