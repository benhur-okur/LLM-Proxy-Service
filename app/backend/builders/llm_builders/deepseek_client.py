import requests
import json

from flask import current_app

from app.backend.builders.llm_builder import LLMBuilder
from app.backend.enums import LLMModels


class DeepSeekClient(LLMBuilder):
    def __init__(self, model_name, api_key=None):
        model_name = model_name or LLMModels.DEEPSEEK_R1.value
        super().__init__(model_name=model_name, api_key=api_key)

    def ask(self, prompt: str) -> str:
        chunks = self.stream(prompt)
        return ''.join(chunks)

    def stream(self, prompt: str):
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:3000",  # İsteğe bağlı
            "X-Title": "LLMProxyApp"  # İsteğe bağlı
        }
        payload = {
            "model": self.model,  # burada: "deepseek/deepseek-r1:free"
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 1024,
            "stream": True
        }

        with requests.post(url, headers=headers, json=payload, stream=True) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines():
                if line:
                    decoded_line = line.decode("utf-8").strip()
                    if decoded_line.startswith("data: "):
                        data_json = decoded_line[len("data: "):]
                        if data_json == "[DONE]":
                            break
                        data = json.loads(data_json)
                        content = data.get("choices", [{}])[0].get("delta", {}).get("content")
                        if content:
                            yield content

    @staticmethod
    def get_default_key():
        return current_app.config.get("DEEPSEEK_KEY")

    @staticmethod
    def get_supported_models():
        supported_models = [
            LLMModels.DEEPSEEK_R1.value
        ]
        return supported_models

    def validate_api_key(self) -> tuple[bool, str]:
        # TODO: validate the API key by making a test request
        return True, ""
