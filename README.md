# NewsGenie v1.2.1

NewsGenie is a LangGraph-based AI information and news assistant. It routes each request as a current-news request, web-search request, or general conversation, then composes a concise answer with source and uncertainty guidance.

The current release is **v1.2.1**, which includes the v1.2.0 quality upgrade plus direct Streamlit Cloud Secrets support.

## Architecture

```text
Streamlit UI / FastAPI
          |
     LangGraph
  classify -> collect -> compose
      |          |
    Groq     NewsAPI + Tavily
          |
     response + warnings
```

## Local setup

```powershell
cd newsgenie
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add keys to `.env` when available:

```text
GROQ_API_KEY=your-groq-key
NEWSAPI_KEY=your-newsapi-key
TAVILY_API_KEY=your-tavily-key
DEMO_MODE=false
```

Run the Streamlit application:

```powershell
streamlit run app.py
```

Run the optional FastAPI service in another terminal:

```powershell
uvicorn api.main:app --reload --port 8000
```

Open `http://localhost:8501` for the UI and `http://localhost:8000/docs` for the API documentation.

The API health check is available at `http://localhost:8000/health`.

## Fallback behavior

- Without `NEWSAPI_KEY`, the UI returns clearly labeled demo news.
- Without `TAVILY_API_KEY`, web search is skipped with a warning.
- Without `GROQ_API_KEY`, news and search results are shown directly and general questions receive a configuration message.
- Provider timeouts and empty responses return a usable response rather than crashing the application.

See [CHANGELOG.md](CHANGELOG.md) for the release and troubleshooting history.
See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for deployment diagnostics and the complete version record.
