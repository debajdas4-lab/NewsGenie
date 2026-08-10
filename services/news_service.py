from datetime import datetime, timezone
from typing import Any

import requests

from core.config import get_settings
from core.models import Article, Category


TRUSTED_DOMAIN_HINTS = {
    "reuters.com", "apnews.com", "bbc.com", "npr.org", "ft.com",
    "wsj.com", "nytimes.com", "theguardian.com", "espn.com",
    "cnbc.com", "bloomberg.com", "techcrunch.com", "theverge.com",
    "thehindu.com", "indianexpress.com", "timesofindia.indiatimes.com",
    "hindustantimes.com", "ndtv.com", "news18.com", "theprint.in",
    "deccanherald.com", "telegraphindia.com", "business-standard.com",
    "livemint.com", "moneycontrol.com", "aninews.in", "ptinews.com",
}


def _source_score(source: str, url: str) -> int:
    text = f"{source} {url}".lower()
    return 3 if any(domain in text for domain in TRUSTED_DOMAIN_HINTS) else 1


def _demo_articles(category: Category, query: str = "") -> list[Article]:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    topic = query or category.title()
    return [
        {
            "title": f"NewsGenie demo briefing: {topic}",
            "description": "Demo content is active. Add a NEWSAPI_KEY to retrieve live headlines.",
            "url": "https://newsapi.org/",
            "source": "NewsGenie demo",
            "published_at": now,
            "category": category,
            "source_score": 0,
        }
    ]


def fetch_news(category: Category, query: str = "") -> tuple[list[Article], list[str]]:
    settings = get_settings()
    if settings.demo_mode or not settings.newsapi_key:
        return _demo_articles(category, query), ["NEWSAPI_KEY is not configured; showing demo content."]

    endpoint = "https://newsapi.org/v2/everything" if query.strip() else "https://newsapi.org/v2/top-headlines"
    params: dict[str, Any] = {
        "apiKey": settings.newsapi_key,
        "pageSize": settings.news_page_size,
        "language": "en",
        "sortBy": "publishedAt",
    }
    if query.strip():
        params["q"] = query
    else:
        # NewsAPI calls its finance category "business".
        params.update({"country": settings.news_country, "category": "business" if category == "finance" else category})

    try:
        response = requests.get(endpoint, params=params, timeout=12)
        response.raise_for_status()
        payload = response.json()
        articles: list[Article] = []
        for item in payload.get("articles", []):
            if not item.get("title") or item.get("title") == "[Removed]":
                continue
            source = (item.get("source") or {}).get("name", "Unknown source")
            url = item.get("url", "")
            articles.append({
                "title": item.get("title", ""),
                "description": item.get("description") or "No description available.",
                "url": url,
                "source": source,
                "published_at": item.get("publishedAt", ""),
                "category": category,
                "source_score": _source_score(source, url),
            })
        if not articles:
            return _demo_articles(category, query), ["The news provider returned no matching articles."]
        return articles, []
    except (requests.RequestException, ValueError) as exc:
        return _demo_articles(category, query), [f"Live news is temporarily unavailable: {exc.__class__.__name__}."]
