from langchain_core.messages import HumanMessage, SystemMessage

from core.config import get_settings


def get_llm():
    settings = get_settings()
    if settings.demo_mode or not settings.groq_api_key:
        return None
    from langchain_groq import ChatGroq
    return ChatGroq(api_key=settings.groq_api_key, model=settings.groq_model, temperature=0.2, max_tokens=1200)


def ask_llm(system_prompt: str, user_prompt: str) -> str | None:
    llm = get_llm()
    if llm is None:
        return None
    try:
        result = llm.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)])
        return str(result.content)
    except Exception:
        # Provider errors should activate the transparent fallback path.
        return None
