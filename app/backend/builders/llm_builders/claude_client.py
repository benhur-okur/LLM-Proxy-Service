import anthropic
import requests

from flask import current_app

from app.backend.builders.llm_builder import LLMBuilder
from app.backend.enums import LLMModels


class ClaudeClient(LLMBuilder):
    def __init__(self, model_name, api_key=None):
        model_name = model_name or LLMModels.CLAUDE_3_5_SONNET.value
        super().__init__(model_name=model_name, api_key=api_key)

    def ask(self, prompt: str) -> str:
        client = anthropic.Anthropic(api_key=self.api_key)
        try:
            message = client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            return message.content.strip()
        except Exception as e:
            raise RuntimeError(f"Claude API error: {e}")

    def stream(self, prompt: str):
        client = anthropic.Anthropic(api_key=self.api_key)
        try:
            stream = client.completions.create(
                model=self.model,
                prompt=prompt,
                max_tokens_to_sample=1024,
                stream=True
            )
            for chunk in stream:
                yield chunk.completion
        except Exception as e:
            raise RuntimeError(f"Claude API streaming error: {e}")

    @staticmethod
    def get_default_key():
        return current_app.config.get("CLAUDE_KEY")

    @staticmethod
    def get_supported_models():
        supported_models = [
            LLMModels.CLAUDE_3_5_SONNET.value
        ]
        return supported_models

    def validate_api_key(self) -> tuple[bool, str]:
        is_valid = True
        error_msg = ''
        url = "https://api.anthropic.com/v1/models"
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01"
        }
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 400:
                data = response.json()
                if "error" in data:
                    msg = data["error"].get("message", "").lower()
                    if "invalid" in msg or "unauthorized" in msg or "forbidden" in msg:
                        is_valid = False
            elif response.status_code != 200:
                is_valid = False
        except Exception as e:
            error_msg = f"[Anthropic Key Validation Error]: {e}"
            print(f"[Anthropic Key Validation Error]: {e}")
            is_valid = False

        return is_valid, error_msg
