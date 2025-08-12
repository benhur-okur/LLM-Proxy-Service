from app.backend.builders.managers.llm_manager import LLMManager
from app.backend.models.app_models import BaseResponse
from app.backend.models.db_models import APIKey
from app.backend.utils.crypto import decrypt_api_key
from app.backend.utils.tools import Tools


class ChatUtils:
    @staticmethod
    def ask(prompt, model_name, user_api_key, user_id):
        response = BaseResponse()
        try:
            if not prompt:
                response.fail(message="prompt is required", response_code=400)
            elif not model_name:
                response.fail(message="model_name is required", response_code=400)
            if not (user_id := Tools.parse_int(user_id)):
                response.fail(message="User ID is not valid!", response_code=400)
            else:
                if not user_api_key:
                    key_entry = APIKey.query.filter_by(user_id=user_id, model_name=model_name).first()
                    if key_entry:
                        user_api_key = decrypt_api_key(key_entry.key_value)
                if not user_api_key:
                    response.fail(message="user_api_key is invalid!", response_code=400)
                else:
                    response.data = LLMManager.ask(prompt=prompt,
                                                   model_name=model_name,
                                                   api_key=user_api_key)
        except Exception as e:
            response.fail(message=e)
        return response
