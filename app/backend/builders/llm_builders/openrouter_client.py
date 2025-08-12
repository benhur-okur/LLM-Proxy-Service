import requests
import json

from flask import current_app

from app.backend.builders.llm_builder import LLMBuilder
from app.backend.enums import LLMModels


class OpenRouterClient(LLMBuilder):
    def __init__(self, model_name, api_key=None):
        model_name = model_name
        super().__init__(model_name=model_name, api_key=api_key)

    def ask(self, prompt: str) -> str:
        return ''.join(self.stream(prompt))

    def stream(self, prompt: str):
        url = "https://openrouter.ai/api/v1/chat/completions"
        app_public_url = current_app.config.get("APP_PUBLIC_URL", "http://localhost:3000")
        app_name = current_app.config.get("APP_NAME", "LLM Proxy Service")
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": app_public_url,
            "X-Title": app_name,
        }

        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 1024,
            "stream": True
            # "provider": sonradan eklenebilir ek özellik olarak!
        }

        with requests.post(url, headers=headers, json=payload, stream=True) as resp:
            try:
                resp.raise_for_status()
            except requests.HTTPError:
                # log the errors
                try:
                    print("OpenRouter error:", resp.status_code, resp.text)
                except:
                    pass
                raise

            for line in resp.iter_lines():
                if not line:
                    continue
                decoded = line.decode("utf-8").strip()
                if not decoded.startswith("data: "):
                    continue
                data_json = decoded[len("data: "):]
                if data_json == "[DONE]":
                    break
                data = json.loads(data_json)
                content = data.get("choices", [{}])[0].get("delta", {}).get("content")
                if content:
                    yield content

    @staticmethod
    def get_default_key():
        return current_app.config.get("OPENROUTER_KEY")

    @staticmethod
    def get_supported_models():
        # TODO: Add supported models.
        supported_models = [
            LLMModels.MIXTRAL_8x7b_INSTRUCT.value
        ]
        return supported_models

    def validate_api_key(self) -> tuple[bool, str]:
        # TODO: validate the API key by making a test request
        return True, ""
