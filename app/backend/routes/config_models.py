from flask import Blueprint, jsonify

from app.backend.builders.managers.llm_manager import LLMManager

config_models_bp = Blueprint("config_models", __name__)


@config_models_bp.route("/models", methods=["GET"])
def get_models():
    models_data = LLMManager.get_supported_models_dict()
    models_list = []

    if isinstance(models_data, dict):
        # Dict ise her bir key'i "name" olarak ekleyerek yeni dict oluştur
        for name, config in models_data.items():
            model_entry = {
                "name": name,
                **config
            }
            models_list.append(model_entry)
    elif isinstance(models_data, list):
        models_list = models_data
    else:
        models_list = []

    return jsonify(models_list), 200
