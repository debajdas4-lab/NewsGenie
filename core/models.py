from typing import Any, Literal, TypedDict


Category = Literal["technology", "finance", "sports", "general"]
Intent = Literal["news", "general", "search"]


class Article(TypedDict, total=False):
    title: str
    description: str
    url: str
    source: str
    published_at: str
    category: str
    source_score: int


class NewsGenieState(TypedDict, total=False):
    query: str
    category: Category
    conversation: list[dict[str, str]]
    intent: Intent
    articles: list[Article]
    search_results: list[dict[str, str]]
    response: str
    warnings: list[str]
    errors: list[str]
    used_fallback: bool
    metadata: dict[str, Any]

