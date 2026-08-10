import streamlit as st

from core.config import APP_VERSION, get_settings
from core.graph import run_newsgenie


st.set_page_config(page_title="NewsGenie", page_icon="📰", layout="wide")

st.markdown("""
<style>
.hero {padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(120deg,#11263d,#176b82); color:white; margin-bottom:1rem;}
.hero h1 {margin:0; font-size:2.4rem;} .hero p {margin:.35rem 0 0; color:#d9f3f7;}
.source-card {padding:.8rem 1rem; border:1px solid #d9e3ea; border-radius:12px; margin:.45rem 0; background:#fbfdff;}
.muted {color:#64748b; font-size:.86rem;}
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []

st.markdown('<div class="hero"><h1>📰 NewsGenie</h1></div>', unsafe_allow_html=True)
st.markdown(
    """
    <style>
    .tagline {
        font-size: 16px;
        color: #64748b;
        margin-top: -10px;
        margin-bottom: 8px;
    }

    .credit {
        font-size: 11px;
        color: #94a3b8;
        font-style: italic;
        margin-top: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True
)
st.markdown(
    """
    <div class="tagline">
        Your careful AI companion for current news, web research,
        and everyday questions.
    </div>

    <div class="credit">
        Designed & developed by D.J.D.
    </div>
    """,
    unsafe_allow_html=True
)

with st.sidebar:
    st.header("News controls")
    category = st.selectbox("Preferred category", ["general", "technology", "finance", "sports"])
    st.caption("NewsGenie labels live-source limitations and avoids treating unverified claims as facts.")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()
    settings = get_settings()
    st.divider()
    st.caption(f"Live news: {'configured' if settings.newsapi_key else 'demo mode'}")
    st.caption(f"Web search: {'configured' if settings.tavily_api_key else 'not configured'}")
    st.caption(f"AI model: {'Groq' if settings.groq_api_key else 'fallback mode'}")
    st.caption(f"NewsGenie version: {APP_VERSION}")


def _quality_label(score: int) -> str:
    return {3: "Official", 2: "Established", 1: "General web", 0: "Social/community"}.get(score, "Unknown")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

query = st.chat_input("Ask for headlines, research, or a general answer...")
if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.markdown(query)
    with st.chat_message("assistant"):
        with st.spinner("Checking sources and preparing your answer..."):
            result = run_newsgenie(query, category, st.session_state.messages[-10:])
        st.markdown(result.get("response", "No response was produced."))
        metadata = result.get("metadata", {})
        if metadata:
            level = metadata.get("evidence_level", "Unknown")
            st.caption(
                f"Evidence: {level} · Sources: {metadata.get('source_count', 0)} · "
                f"Official: {metadata.get('official_sources', 0)} · "
                f"Credible domains: {metadata.get('credible_domains', 0)} · "
                f"NewsGenie {metadata.get('version', APP_VERSION)}"
            )
            sources = metadata.get("sources", [])
            if sources:
                with st.expander("View sources and quality labels"):
                    for source in sources:
                        title = source.get("title", "Untitled")
                        url = source.get("url", "")
                        publisher = source.get("publisher", "Unknown")
                        quality = int(source.get("quality", 0))
                        st.markdown(
                            f"**{title}**  \n{publisher} · {_quality_label(quality)} · "
                            f"[Open source]({url})"
                        )
        for warning in result.get("warnings", []):
            st.info(warning)
        st.session_state.messages.append({"role": "assistant", "content": result.get("response", "")})

st.divider()
st.caption("NewsGenie is an information assistant. Check linked publisher sources before making consequential decisions.")
