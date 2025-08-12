import requests
from flask import current_app
from google import genai
import time
from app.backend.builders.llm_builder import LLMBuilder
from app.backend.enums import LLMModels


class GeminiClient(LLMBuilder):
    def __init__(self, model_name, api_key=None):
        model_name = model_name or LLMModels.GEMINI_2_5_FLASH.value
        super().__init__(model_name=model_name, api_key=api_key)

    def ask(self, prompt: str):
        client = genai.Client(api_key=self.api_key)
        try:
            resp = client.models.generate_content(
                model=self.model,
                contents=prompt,
            )
            text = getattr(resp, "text", None)
            if text is not None:
                return text

            try:
                if hasattr(resp, "candidates") and resp.candidates:
                    cand0 = resp.candidates[0]
                    parts = getattr(getattr(cand0, "content", None), "parts", None)
                    if parts:
                        return "".join(getattr(p, "text", "") for p in parts)
            except:
                pass

            return str(resp)

        except Exception as e:
            raise RuntimeError(f"Gemini API error: {e}")

    def stream(self, prompt: str):
        client = genai.Client(api_key=self.api_key)
        try:
            #prefer native streaming (if SDK supports it)
            resp = client.models.generate_content(
                model=self.model,
                contents=prompt,
                stream=True,
            )

            got_any_chunk = False
            for chunk in resp:
                piece = getattr(chunk, "text", None)

                if not piece:
                    try:
                        if hasattr(chunk, "candidates") and chunk.candidates:
                            cand0 = chunk.candidates[0]
                            content = getattr(cand0, "content", None)
                            parts = getattr(content, "parts", None) if content else None
                            if parts:
                                piece = "".join(getattr(p, "text", "") for p in parts) or None
                    except:
                        piece = None

                if piece:
                    got_any_chunk = True
                    yield piece

            # Some builds buffer and only return once; if nothing streamed, fallback
            if not got_any_chunk:
                final = client.models.generate_content(model=self.model, contents=prompt)
                text = getattr(final, "text", None)
                if text is None:
                    try:
                        if hasattr(final, "candidates") and final.candidates:
                            cand0 = final.candidates[0]
                            parts = getattr(getattr(cand0, "content", None), "parts", None)
                            if parts:
                                text = "".join(getattr(p, "text", "") for p in parts)
                    except:
                        text = None
                if text is None:
                    text = str(final)

                #manual chunking fallback
                for i in range(0, len(text), 32):
                    yield text[i:i+32]
                    time.sleep(0.02)

        except TypeError:
            # SDK doesn’t support stream=True →> return to non-stream
            final = client.models.generate_content(model=self.model, contents=prompt)
            text = getattr(final, "text", None)
            if text is None:
                try:
                    if hasattr(final, "candidates") and final.candidates:
                        cand0 = final.candidates[0]
                        parts = getattr(getattr(cand0, "content", None), "parts", None)
                        if parts:
                            text = "".join(getattr(p, "text", "") for p in parts)
                except:
                    text = None
            if text is None:
                text = str(final)

            for i in range(0, len(text), 32):
                yield text[i:i+32]
                time.sleep(0.02)

        except Exception as e:
            raise RuntimeError(f"Gemini API error: {e}")

    @staticmethod
    def get_default_key():
        return current_app.config.get("GEMINI_KEY")

    @staticmethod
    def get_supported_models():
        supported_models = [
            LLMModels.GEMINI_2_5_FLASH.value
        ]
        return supported_models

    def validate_api_key(self) -> tuple[bool, str]:
        is_valid = True
        error_msg = ''
        url = f"https://generativelanguage.googleapis.com/v1/models?key={self.api_key}"
        try:
            response = requests.get(url)
            if response.status_code != 200:
                is_valid = False
        except Exception as e:
            error_msg = f"[Gemini Key Validation Error]: {e}"
            print(f"[Gemini Key Validation Error]: {e}")
            is_valid = False
        return is_valid, error_msg
