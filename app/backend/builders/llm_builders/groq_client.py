import requests
import json

from flask import current_app

from app.backend.builders.llm_builder import LLMBuilder
from app.backend.enums import LLMModels


class GroqClient(LLMBuilder):  # TODO: This is not xAI's Grok!
    def __init__(self, model_name, api_key=None):
        model_name = model_name or LLMModels.MIXTRAL_8x7b_INSTRUCT.value
        super().__init__(model_name=model_name, api_key=api_key)

    def ask(self, prompt: str) -> str:
        chunks = self.stream(prompt)
        return ''.join(chunks)

    def stream(self, prompt: str):
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,  # örnek: "mixtral-8x7b-32768"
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
        return current_app.config.get("GROQ_KEY")

    @staticmethod
    def get_supported_models():
        supported_models = [
            LLMModels.MIXTRAL_8x7b_INSTRUCT.value
        ]
        return supported_models

    def validate_api_key(self) -> tuple[bool, str]:
        is_valid = True
        error_msg = ''
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {
            "model": "grok-1",
            "messages": [{"role": "user", "content": "Hello"}],
            "max_tokens": 5
        }
        try:
            response = requests.post(url, headers=headers, json=payload)
            if response.status_code == 400:
                data = response.json()
                if "error" in data:
                    msg = data["error"].get("message", "").lower()
                    if "invalid" in msg or "unauthorized" in msg or "forbidden" in msg:
                        is_valid = False
            elif response.status_code != 200:
                is_valid = False
        except Exception as e:
            print(f"[Grok Key Validation Error]: {e}")
            is_valid = False

        return is_valid, error_msg
