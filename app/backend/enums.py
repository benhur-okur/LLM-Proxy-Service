from enum import Enum


class LLMTypes(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"
    GROQ = "groq"
    DEEPSEEK = "deepseek"


class LLMModels(Enum):
    GPT_4o_MINI = "gpt-4o-mini"
    GEMINI_2_5_FLASH = "gemini-2.5-flash"
    CLAUDE_3_5_SONNET = "anthropic/claude-3.5-sonnet"
    MIXTRAL_8x7b_INSTRUCT = "mistralai/mixtral-8x7b-instruct"
    DEEPSEEK_R1 = "deepseek/deepseek-r1:free"
