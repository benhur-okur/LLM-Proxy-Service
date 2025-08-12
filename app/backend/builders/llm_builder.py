from abc import ABC, abstractmethod
from typing import Iterable


class LLMBuilder(ABC):
    def __init__(self, model_name, api_key=None):
        self.model = model_name
        self.api_key = api_key or self.get_default_key()

    @abstractmethod
    def ask(self, prompt: str) -> str:
        """Return the full, finished completion."""
        ...

    @abstractmethod
    def stream(self, prompt: str) -> Iterable[str]:
        """Yield text chunks (SSE / generator style)."""
        ...

    @staticmethod
    @abstractmethod
    def get_default_key() -> str:
        """ Return the default API key for the model."""
        ...

    @abstractmethod
    def validate_api_key(self) -> tuple[bool, str]:
        pass

    @staticmethod
    @abstractmethod
    def get_supported_models() -> list[str]:
        pass
