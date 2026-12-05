"""Free, local LLM client backed by Ollama (no paid API keys)."""

from .client import OllamaClient, LLMError

__all__ = ["OllamaClient", "LLMError"]
