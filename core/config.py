from functools import lru_cache
import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

APP_VERSION = "1.2.3"


class Settings(BaseModel):
    groq_api_key: str = Field(default="", validation_alias="GROQ_API_KEY")
    groq_model: str = Field(default="llama-3.3-70b-versatile", validation_alias="GROQ_MODEL")
    newsapi_key: str = Field(default="", validation_alias="NEWSAPI_KEY")
    tavily_api_key: str = Field(default="", validation_alias="TAVILY_API_KEY")
    demo_mode: bool = Field(default=True, validation_alias="DEMO_MODE")
    news_country: str = Field(default="us", validation_alias="NEWS_COUNTRY")
    news_page_size: int = Field(default=8, validation_alias="NEWS_PAGE_SIZE")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    values = dict(os.environ)
    # Streamlit Cloud stores secrets in st.secrets rather than .env.
    # Environment variables remain the primary source for Render/local use.
    try:
        import streamlit as st
        secret_keys = (
            "GROQ_API_KEY", "GROQ_MODEL", "NEWSAPI_KEY", "TAVILY_API_KEY",
            "DEMO_MODE", "NEWS_COUNTRY", "NEWS_PAGE_SIZE",
        )
        for key in secret_keys:
            if not values.get(key) and key in st.secrets:
                values[key] = st.secrets[key]
    except Exception:
        # FastAPI/Render can run without Streamlit secrets being available.
        pass
    return Settings.model_validate(values)
