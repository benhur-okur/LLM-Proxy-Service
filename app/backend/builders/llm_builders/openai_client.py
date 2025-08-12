import requests

from flask import current_app
from openai import OpenAI

from app.backend.builders.llm_builder import LLMBuilder
from app.backend.enums import LLMModels


class OpenAIClient(LLMBuilder):
    def __init__(self, model_name, api_key=None):
        model_name = model_name or LLMModels.GPT_4o_MINI.value
        super().__init__(model_name=model_name, api_key=api_key)

    def ask(self, prompt: str) -> str:
        client = OpenAI(api_key=self.api_key)
        try:
            response = client.responses.create(
                model=self.model,
                input=prompt,
            )
            return response.output_text.strip()
        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {e}")

    def stream(self, prompt: str):
        client = OpenAI(api_key=self.api_key)
        try:
            response_stream = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                stream=True
            )
            for chunk in response_stream:
                choices = chunk.choices
                if choices and len(choices) > 0:
                    delta = choices[0].delta
                    if hasattr(delta, "content"):
                        yield delta.content
        except Exception as e:
            raise RuntimeError(f"OpenAI API streaming error: {e}")

    @staticmethod
    def get_default_key():
        return current_app.config.get("OPENAI_KEY")

    @staticmethod
    def get_supported_models():
        supported_models = [
            LLMModels.GPT_4o_MINI.value
        ]
        return supported_models

    def validate_api_key(self) -> tuple[bool, str]:
        is_valid = True
        error_msg = ''
        url = "https://api.openai.com/v1/models"
        headers = {"Authorization": f"Bearer {self.api_key}"}
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 400:
                # Bad Request olabilir ama anahtar geçerli olabilir.
                # Hata mesajına bak:
                data = response.json()
                # Eğer hata anahtar ile ilgili değilse (örneğin parametre hatası) geçerli say.
                if "error" in data:
                    msg = data["error"].get("message", "").lower()
                    if "invalid" in msg or "unauthorized" in msg or "forbidden" in msg:
                        is_valid = False
            elif response.status_code != 200:
                is_valid = False
        except Exception as e:
            error_msg = f"[OpenAI Key Validation Error]: {e}"
            print(f"[OpenAI Key Validation Error]: {e}")
            is_valid = False
        return is_valid, error_msg
