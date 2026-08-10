# NewsGenie Release Notes

## Version 1.2.2 - Indian publisher recognition

Date: 2026-08-11

- Added prominent Indian publishers and news agencies to NewsAPI source hints and Tavily source scoring.
- Added The Hindu, The Indian Express, Times of India, Hindustan Times, NDTV, News18, ThePrint, Deccan Herald, Telegraph India, Business Standard, LiveMint, Moneycontrol, ANI, and PTI.
- Updated the application version to `1.2.2`.

## Version 1.2.1 - Cloud secrets compatibility

Date: 2026-08-10

- Added Streamlit Cloud `st.secrets` support in `core/config.py`.
- Preserved Render and local `.env` environment-variable support.
- Unified the configuration path across all deployment environments.


## Version 1.2.0 — Quality, transparency, and production-readiness upgrade

Date: 2026-08-10

### Changes made

1. Added safer Groq error handling so provider/network errors activate a fallback instead of crashing the graph.
2. Added a FastAPI `/health` endpoint.
3. Added structured evidence metadata to every response: confidence level, source count, official-source count, credible-domain count, and source cards.
4. Added recent conversation context to the Groq answer prompt.
5. Added a clearer NewsAPI-to-Tavily fallback message.
6. Added source cards and quality labels to the Streamlit UI.
7. Added version display for `1.2.0` in the UI, API, and response metadata.

### Validation

- Python compilation passed.
- Offline demo-mode graph smoke test passed.
- API version and `/health` route verified.
- Evidence scoring verified for official and low-confidence sources.

## Version 1.1.0 — Source-aware answers and troubleshooting visibility

Date: 2026-08-10

### Changes made

1. Added `APP_VERSION = "1.1.0"` in `core/config.py`.
2. Added version visibility in the Streamlit sidebar and FastAPI root response.
3. Added a fallback from NewsAPI to Tavily when a news request returns no matching result or demo content.
4. Added source-quality scoring: `3` official, `2` established publisher, `1` other web source, and `0` social/community source.
5. Added evidence assessment using credible-domain and official-source counts.
6. Updated the Groq prompt so `Verified fact` is reserved for high-evidence answers, while lower-confidence results use `Reported information`.
7. Social sources are explicitly identified as lower-confidence material.

### Troubleshooting reference

If the app displays version `1.1.0`, the source-aware workflow is active. If it displays an older version, restart the local process or redeploy the latest GitHub commit.

### Known limitation

Source scoring is a transparent heuristic, not a complete fact-checking system. A high evidence level means the retrieved sources meet the configured quality rule; it does not guarantee that every claim is true.
