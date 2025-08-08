from app.backend.llm_proxy.services.openai_client import OpenAIClient
from app.backend.llm_proxy.services.claude_client import ClaudeClient
from app.backend.llm_proxy.services.gemini_client import GeminiClient
from app.backend.llm_proxy.services.groq_client  import GroqClient
from app.backend.llm_proxy.services.deepseek_client import DeepSeekClient
from app.backend.llm_proxy.services.openrouter_client import OpenRouterClient

CLIENT_REGISTRY = {
    "openai":    OpenAIClient(),
    "anthropic": OpenRouterClient(),
    "gemini":    GeminiClient(),
    "groq":      GroqClient(),
    "deepseek":  DeepSeekClient(),
}