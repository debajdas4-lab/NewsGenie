# NewsGenie Troubleshooting and Version History

## Current release: v1.2.2

The current localhost implementation is **NewsGenie v1.2.2**. Confirm the running version from:

- Streamlit sidebar: `NewsGenie version: 1.2.2`
- FastAPI root: `http://localhost:8000/`
- Health check: `http://localhost:8000/health`
- API response metadata: `metadata.version: 1.2.2`

### v1.2.2 - Indian publisher recognition

- Added prominent Indian publishers and news agencies to source-quality scoring.
- Added recognition for The Hindu, The Indian Express, Times of India, Hindustan Times, NDTV, News18, ThePrint, Deccan Herald, Telegraph India, Business Standard, LiveMint, Moneycontrol, ANI, and PTI.

### v1.2.1 - Cloud secrets compatibility

- Added direct support for Streamlit Cloud `st.secrets`.
- Render continues to use normal environment variables.
- The same configuration names now work locally, on Streamlit Cloud, and on Render.

## Version history

### v1.0.0 - Initial implementation

- Streamlit interactive interface
- FastAPI service
- LangGraph request workflow
- Groq response generation
- NewsAPI integration
- Optional Tavily web search
- Demo-mode fallback

### v1.1.0 - Source-aware answers

- Added NewsAPI-to-Tavily fallback for missing or newly published stories.
- Added source-quality scoring.
- Added evidence levels.
- Restricted the use of `Verified fact` in the AI prompt.
- Added version visibility in the API and UI.

### v1.2.0 - Quality and transparency upgrade

- Added official, established, general-web, and social source labels.
- Added source cards with publisher, URL, and quality level.
- Added source count, official-source count, credible-domain count, and evidence level to response metadata.
- Added recent conversation context to AI responses.
- Added safer Groq and provider error handling.
- Added the `/health` endpoint.
- Improved the NewsAPI-to-Tavily fallback message.
- Made demo mode fully offline by preventing Groq calls when `DEMO_MODE=true`.
- Added release validation and local smoke-test records.

## Common troubleshooting

### Demo content appears

Check `.env`:

```env
DEMO_MODE=false
NEWSAPI_KEY=your_newsapi_key
TAVILY_API_KEY=your_tavily_key
GROQ_API_KEY=your_groq_key
```

Restart Streamlit after changing the file.

### NewsAPI returns no matching articles

This is not necessarily an application failure. NewsGenie should use Tavily as a fallback and display a message explaining that the fallback was used. Newly published stories may not yet be indexed by NewsAPI.

### The answer contains social-media sources

The application labels these as lower-confidence sources. For a high-confidence answer, confirm the result through an official federation, an established sports publisher, or two independent credible domains.

### LangGraph is not found

Start the application from the NewsGenie virtual environment:

```powershell
cd newsgenie
.\.venv\Scripts\Activate.ps1
python -m uvicorn api.main:app --reload --port 8000
streamlit run app.py
```

### The displayed version is old

Stop and restart the local services. For cloud deployment, upload the latest GitHub files and trigger a clean redeploy. Confirm that the root endpoint returns `1.2.0`.

## Validation record for v1.2.0

- Python compilation: passed
- Offline demo-mode graph smoke test: passed
- FastAPI version check: passed
- FastAPI health endpoint check: passed
- Official-source evidence scoring: passed
- Low-confidence social-source scoring: passed
