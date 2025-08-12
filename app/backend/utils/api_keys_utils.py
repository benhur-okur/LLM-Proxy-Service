from app.backend.builders.managers.llm_manager import LLMManager
from app.backend.models.app_models import BaseResponse


class APIKeysUtils:
    @staticmethod
    def validate_api_key(model_name, api_key):
        response = BaseResponse()
        try:
            if not model_name:
                response.fail('model_name is required', response_code=400)
            elif not api_key:
                response.fail('api_key is required', response_code=400)
            else:
                llm_instance = LLMManager.create_llm_instance(model_name, api_key)
                is_valid, error_msg = llm_instance.validate_api_key()
                response.data = {"valid": is_valid, "error": error_msg}
        except Exception as e:
            response.fail(message=e)
        return response
