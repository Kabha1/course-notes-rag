"""Language models: Anthropic Claude (API key) or Ollama (free, runs locally)."""

import requests

from app.config import Settings


class AnthropicLLM:
    def __init__(self, model: str):
        from anthropic import Anthropic

        self.client = Anthropic()  # reads ANTHROPIC_API_KEY
        self.model = model

    def generate(self, prompt: str) -> str:
        reply = self.client.messages.create(
            model=self.model,
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}],
        )
        return reply.content[0].text


class OllamaLLM:
    def __init__(self, model: str, url: str):
        self.model = model
        self.url = url.rstrip("/")

    def generate(self, prompt: str) -> str:
        resp = requests.post(
            f"{self.url}/api/generate",
            json={"model": self.model, "prompt": prompt, "stream": False},
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()["response"]


def get_llm(settings: Settings):
    if settings.provider == "anthropic":
        return AnthropicLLM(settings.anthropic_model)
    if settings.provider == "ollama":
        return OllamaLLM(settings.ollama_model, settings.ollama_url)
    raise ValueError(f"Unknown LLM_PROVIDER: {settings.provider} (use 'anthropic' or 'ollama')")
