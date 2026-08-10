from urllib.parse import urlparse

from core.config import get_settings


OFFICIAL_DOMAINS = {"bwfbadminton.com", "olympics.com", "news.un.org"}
ESTABLISHED_DOMAINS = {
    "reuters.com", "apnews.com", "bbc.com", "espn.com", "cnbc.com",
    "theguardian.com", "nytimes.com", "indianexpress.com", "timesofindia.indiatimes.com",
    "thehindu.com", "ndtv.com", "ptinews.com", "sports.ndtv.com",
    "hindustantimes.com", "news18.com", "theprint.in", "deccanherald.com",
    "telegraphindia.com", "business-standard.com", "livemint.com",
    "moneycontrol.com", "aninews.in",
}
SOCIAL_DOMAINS = {"reddit.com", "instagram.com", "facebook.com", "x.com", "twitter.com", "youtube.com"}


def _domain(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.")


def _source_score(url: str) -> int:
    domain = _domain(url)
    if domain in OFFICIAL_DOMAINS or any(domain.endswith("." + x) for x in OFFICIAL_DOMAINS):
        return 3
    if domain in ESTABLISHED_DOMAINS or any(domain.endswith("." + x) for x in ESTABLISHED_DOMAINS):
        return 2
    if domain in SOCIAL_DOMAINS or any(domain.endswith("." + x) for x in SOCIAL_DOMAINS):
        return 0
    return 1


def search_web(query: str) -> tuple[list[dict[str, str]], list[str]]:
    settings = get_settings()
    if not settings.tavily_api_key:
        return [], ["TAVILY_API_KEY is not configured; web search was skipped."]
    try:
        from tavily import TavilyClient
        result = TavilyClient(api_key=settings.tavily_api_key).search(
            query=query, search_depth="basic", max_results=5, include_answer=False
        )
        items = []
        for x in result.get("results", []):
            url = x.get("url", "")
            items.append({
                "title": x.get("title", "Untitled"),
                "url": url,
                "content": x.get("content", ""),
                "domain": _domain(url),
                "source_score": _source_score(url),
            })
        return items, [] if items else ["Web search returned no results."]
    except Exception as exc:
        return [], [f"Web search is temporarily unavailable: {exc.__class__.__name__}."]
