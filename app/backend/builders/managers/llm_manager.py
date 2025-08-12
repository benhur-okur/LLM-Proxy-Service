#!/usr/bin/python3
# -*- coding: utf-8 -*-
# Copyright (C) Sarp Cyber Security - All Rights Reserved
# Unauthorized copying of this file, via any medium is strictly prohibited
# Proprietary and confidential
from app.backend.enums import LLMTypes


class LLMManager:
    @staticmethod
    def ask(prompt, model_name, api_key):
        llm_instance = LLMManager.create_llm_instance(model_name=model_name)
        if not llm_instance:
            raise ValueError(f"Unknown model: {model_name}")
        answer = llm_instance.ask(prompt=prompt, api_key=api_key)
        return answer

    @staticmethod
    def stream(prompt, model_name, api_key):
        llm_instance = LLMManager.create_llm_instance(model_name=model_name)
        if not llm_instance:
            raise ValueError(f"Unknown model: {model_name}")
        answer = llm_instance.stream(prompt=prompt, api_key=api_key)
        return answer

    @staticmethod
    def get_all_supported_llm_types():
        from app.backend.builders.llm_builders.deepseek_client import DeepSeekClient
        from app.backend.builders.llm_builders.gemini_client import GeminiClient
        from app.backend.builders.llm_builders.groq_client import GroqClient
        from app.backend.builders.llm_builders.openai_client import OpenAIClient
        from app.backend.builders.llm_builders.openrouter_client import OpenRouterClient

        llm_type_map = {
            LLMTypes.OPENAI.value: OpenAIClient,
            LLMTypes.ANTHROPIC.value: OpenRouterClient,
            LLMTypes.GEMINI.value: GeminiClient,
            LLMTypes.GROQ.value: GroqClient,
            LLMTypes.DEEPSEEK.value: DeepSeekClient,
        }

        return llm_type_map

    @staticmethod
    def get_supported_models_dict():
        llm_type_models = {}
        llm_type_map = LLMManager.get_all_supported_llm_types()
        for llm_type, model_class in llm_type_map.items():
            models = model_class.get_supported_models()
            for model_name in models:
                llm_type_models[model_name] = {
                    "type": llm_type,
                    "model_class": model_class,
                    "default_api_key": model_class.get_default_key()
                }
        return llm_type_models

    @staticmethod
    def get_llm(llm_type):
        llm_type_map = LLMManager.get_all_supported_llm_types()
        return llm_type_map.get(llm_type)

    @staticmethod
    def get_llm_with_model_name(model_name):
        supported_models_dict = LLMManager.get_supported_models_dict()
        return supported_models_dict.get(model_name)

    @staticmethod
    def create_llm_instance(llm_type=None, model_name=None):
        return_llm_instance = None
        model_class = None
        if llm_type:
            model_class = LLMManager.get_llm(llm_type)
        elif model_name:
            llm_type_dict = LLMManager.get_llm_with_model_name(model_name)
            model_class = llm_type_dict[model_name]['model_class'] if llm_type_dict else None
        if model_class:
            return_llm_instance = model_class(model_name=model_name)
        return return_llm_instance
