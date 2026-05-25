from config import get_settings


def get_llm(temperature: float = 0, max_tokens: int = 1000, streaming: bool = False):
    setting = get_settings()
    provider = setting.llm_provider.lower()
    model = setting.llm_model

    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=model, temperature=temperature, max_tokens=max_tokens, streaming=streaming)

    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=model, temperature=temperature, max_tokens=max_tokens, streaming=streaming)

    elif provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(model=model, temperature=temperature, max_tokens=max_tokens, streaming=streaming)

    else:
        raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")
