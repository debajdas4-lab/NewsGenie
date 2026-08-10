from langgraph.graph import END, START, StateGraph

from core.config import APP_VERSION
from core.llm import ask_llm
from core.models import NewsGenieState
from services.news_service import fetch_news
from services.search_service import search_web


def _heuristic_intent(query: str) -> str:
    q = query.lower()
    news_words = {"news", "latest", "today", "headline", "headlines", "update", "updates", "what happened"}
    return "news" if any(word in q for word in news_words) else "general"


def classify_query(state: NewsGenieState) -> NewsGenieState:
    query = state.get("query", "")
    answer = ask_llm(
        "Classify the user request. Return exactly one word: news, search, or general. Use news for current headlines and search for current factual web research.",
        query,
    )
    intent = answer.strip().lower() if answer else _heuristic_intent(query)
    if intent not in {"news", "search", "general"}:
        intent = _heuristic_intent(query)
    return {"intent": intent}


def collect_information(state: NewsGenieState) -> NewsGenieState:
    intent = state.get("intent", "general")
    warnings = list(state.get("warnings", []))
    if intent == "news":
        articles, messages = fetch_news(state.get("category", "general"), state.get("query", ""))
        updates: NewsGenieState = {"articles": articles, "warnings": warnings + messages}
        # A specific event may not be indexed by NewsAPI. Use Tavily as a
        # secondary research source instead of returning only demo content.
        if messages or not articles:
            results, search_messages = search_web(state.get("query", ""))
            updates["search_results"] = results
            updates["warnings"] = updates["warnings"] + search_messages
            if results:
                updates["warnings"].append("NewsAPI did not return a matching article; Tavily web search was used as a fallback.")
        return updates
    if intent == "search":
        results, messages = search_web(state.get("query", ""))
        return {"search_results": results, "warnings": warnings + messages}
    return {"articles": [], "search_results": [], "warnings": warnings}


def _format_articles(articles: list[dict]) -> str:
    return "\n".join(f"- {a['title']} | {a['source']} | {a['url']}\n  {a['description']}" for a in articles[:8]) or "No live articles were found."


def _format_search(results: list[dict]) -> str:
    return "\n".join(
        f"- {x['title']} | {x.get('domain', x['url'])} | source_quality={x.get('source_score', 1)} | {x['url']}\n  {x['content'][:500]}"
        for x in results[:5]
    ) or "No web results were found."


def _evidence_assessment(state: NewsGenieState) -> tuple[str, int, int]:
    articles = state.get("articles", [])
    results = state.get("search_results", [])
    scores = [int(item.get("source_score", 0)) for item in articles + results]
    credible_domains = {
        item.get("domain") or item.get("source", "")
        for item in articles + results
        if int(item.get("source_score", 0)) >= 2
    }
    official_count = sum(1 for score in scores if score >= 3)
    credible_count = len(credible_domains)
    if official_count >= 1 or credible_count >= 2:
        return "High", credible_count, official_count
    if credible_count == 1 or any(score == 1 for score in scores):
        return "Moderate", credible_count, official_count
    return "Low", credible_count, official_count


def _source_metadata(state: NewsGenieState) -> list[dict[str, str | int]]:
    sources: list[dict[str, str | int]] = []
    for item in state.get("articles", []):
        sources.append({
            "title": item.get("title", "Untitled"),
            "publisher": item.get("source", "Unknown publisher"),
            "url": item.get("url", ""),
            "date": item.get("published_at", ""),
            "quality": int(item.get("source_score", 0)),
        })
    for item in state.get("search_results", []):
        sources.append({
            "title": item.get("title", "Untitled"),
            "publisher": item.get("domain", "Web source"),
            "url": item.get("url", ""),
            "date": "",
            "quality": int(item.get("source_score", 0)),
        })
    return sources


def _metadata(state: NewsGenieState, evidence_level: str, credible_count: int, official_count: int) -> dict:
    return {
        "version": APP_VERSION,
        "evidence_level": evidence_level,
        "credible_domains": credible_count,
        "official_sources": official_count,
        "source_count": len(_source_metadata(state)),
        "sources": _source_metadata(state),
    }


def compose_response(state: NewsGenieState) -> NewsGenieState:
    query = state.get("query", "")
    intent = state.get("intent", "general")
    evidence_level, credible_count, official_count = _evidence_assessment(state)
    if intent == "news":
        news_sources = _format_articles(state.get("articles", []))
        web_sources = _format_search(state.get("search_results", []))
        sources = news_sources if state.get("search_results") is None else news_sources + "\n\nAdditional web research:\n" + web_sources
    else:
        sources = _format_search(state.get("search_results", []))
    conversation = state.get("conversation", [])[-8:]
    conversation_text = "\n".join(f"{m.get('role', 'user')}: {m.get('content', '')}" for m in conversation)
    if intent == "general":
        prompt = f"Answer this question clearly and briefly. If it asks for current facts, say that live sources are needed.\nRecent conversation:\n{conversation_text}\nQuestion: {query}"
    else:
        prompt = f"""Answer the user using only the supplied source material. Do not invent details.
Evidence assessment: {evidence_level} (credible domains: {credible_count}, official sources: {official_count}).
Use the heading 'Verified fact' only when the evidence assessment is High. Otherwise use 'Reported information'.
Never write 'Uncertainty: None' unless the evidence assessment is High. If sources include social media, explicitly label them as lower-confidence supporting material.
Include a concise source note and mention the event date when available.
Use recent conversation context only to resolve references, not as evidence.
User request: {query}
Recent conversation:
{conversation_text}
Source material:
{sources}"""
    answer = ask_llm(
        "You are NewsGenie, a careful information assistant. Prefer primary or established sources, state dates, avoid sensational claims, and never present an unverified allegation as fact.",
        prompt,
    )
    if answer:
        return {
            "response": answer,
            "used_fallback": False,
            "metadata": _metadata(state, evidence_level, credible_count, official_count),
        }
    if intent == "news":
        response = "Here is the latest available briefing:\n\n" + sources
    elif intent == "search":
        response = "I found these web results. Review the linked sources before relying on them:\n\n" + sources
    else:
        response = "Groq is not configured yet. Add GROQ_API_KEY to receive conversational answers."
    return {
        "response": response,
        "used_fallback": True,
        "metadata": _metadata(state, evidence_level, credible_count, official_count),
    }


def build_graph():
    workflow = StateGraph(NewsGenieState)
    workflow.add_node("classify_query", classify_query)
    workflow.add_node("collect_information", collect_information)
    workflow.add_node("compose_response", compose_response)
    workflow.add_edge(START, "classify_query")
    workflow.add_edge("classify_query", "collect_information")
    workflow.add_edge("collect_information", "compose_response")
    workflow.add_edge("compose_response", END)
    return workflow.compile()


GRAPH = build_graph()


def run_newsgenie(query: str, category: str = "general", conversation: list[dict[str, str]] | None = None) -> NewsGenieState:
    return GRAPH.invoke({"query": query, "category": category, "conversation": conversation or [], "warnings": [], "errors": []})
