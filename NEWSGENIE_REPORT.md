# NewsGenie v1.1.0: Design and Implementation Report

## Release identification

This document describes **NewsGenie v1.2.1**, released on 2026-08-10. The version is shown in the Streamlit sidebar, response metadata, and FastAPI root endpoint so deployment and troubleshooting notes can identify the running code.

Version 1.2.0 adds source-quality metadata, confidence labels, conversation context, safer provider error handling, source cards, and a `/health` endpoint. See [CHANGELOG.md](CHANGELOG.md) for the complete release history.

## 1. AI chatbot design

NewsGenie classifies each user message into one of three routes:

- **News:** current headlines, category briefings, or latest updates.
- **Search:** a request that needs current web research or supporting links.
- **General:** an ordinary conversational or explanatory question.

The classifier uses Groq when configured and a deterministic keyword fallback when it is not. Conversation messages are retained in Streamlit session state and passed into the workflow so the assistant can use recent context.

The response policy is deliberately conservative: identify dates, distinguish sourced facts from uncertainty, avoid sensational language, and encourage users to inspect publisher links before making consequential decisions. The application does not claim that an article is true merely because an API returned it; it presents the source and an explicit limitation note.

## 2. Real-time news integration

NewsAPI provides category headlines and keyword-based article search. The supported UI categories are technology, finance, sports, and general. Finance is translated to NewsAPI's `business` category. Each article is normalized to title, description, publisher, timestamp, URL, and a simple source hint score.

Example request types:

```text
technology -> latest technology headlines
finance    -> current business and market headlines
sports     -> current sports headlines
```

Tavily is an optional web-search tool for requests that need broader external research. Search results are returned with title, URL, and a short content excerpt.

## 3. LangGraph workflow

```text
START
  |
  v
classify_query
  |
  v
collect_information ---- NewsAPI for news
        |                Tavily for search
        v
compose_response ------- Groq or transparent fallback
        |
        v
       END
```

Every node returns state updates. This makes the workflow easy to extend with user profiles, source verification, citation formatting, caching, or a human review step later.

## 4. Error handling and fallback mechanisms

- Missing NewsAPI key: return clearly labelled demo content.
- NewsAPI timeout or empty response: return demo content and a warning.
- Missing Tavily key: skip web search and explain why.
- Missing Groq key: show source material directly for news/search and provide a configuration message for general questions.
- Invalid classifier output: fall back to deterministic intent detection.
- Provider exceptions: catch them at the integration boundary and keep the UI responsive.

## 5. Performance and maintainability

Provider calls use bounded timeouts. API-specific code is separated from graph orchestration and UI code. The graph is compiled once at import time. Streamlit session state retains only the recent conversation sent to the workflow, limiting prompt growth.
