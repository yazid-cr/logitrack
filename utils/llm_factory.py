"""
Factory pour créer le bon LLM selon le fournisseur configuré (Groq ou OpenAI).
"""
from config import LLM_PROVIDER, MODEL_NAME, VISION_MODEL, TEMPERATURE, MAX_TOKENS


def get_llm(model: str = None, temperature: float = None, max_tokens: int = None):
    """Retourne un LLM chat selon le fournisseur configuré."""
    _model       = model       or MODEL_NAME
    _temperature = temperature if temperature is not None else TEMPERATURE
    _max_tokens  = max_tokens  or MAX_TOKENS

    if LLM_PROVIDER == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=_model,
            temperature=_temperature,
            max_tokens=_max_tokens,
        )
    else:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=_model,
            temperature=_temperature,
            max_tokens=_max_tokens,
        )


def get_vision_llm():
    """Retourne un LLM vision selon le fournisseur configuré."""
    if LLM_PROVIDER == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(
            model=VISION_MODEL,
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
        )
    else:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=VISION_MODEL,
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
        )
