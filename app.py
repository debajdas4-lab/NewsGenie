import re
from pathlib import Path

import streamlit as st

from core.config import APP_VERSION, get_settings
from core.graph import run_newsgenie


st.set_page_config(
    page_title="NewsGenie",
    page_icon="\U0001F4F0",
    layout="wide",
)


st.markdown(
    """
    <style>
    .hero {
        padding: 1.4rem 1.6rem;
        border-radius: 18px;
        background: linear-gradient(120deg, #11263d, #176b82);
        color: white;
        margin-bottom: 1rem;
    }

    .hero h1 {
        margin: 0;
        font-size: 2.4rem;
    }

    .hero p {
        margin: 0.35rem 0 0;
        color: #d9f3f7;
    }

    .credit {
        font-size: 8px;
        color: #94a3b8;
        font-style: italic;
        margin-top: 2px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def clean_response(text: str) -> str:
    """Clean display-only formatting issues from AI responses."""

    if not text:
        return "No response was produced."

    # Convert Markdown links into readable link text.
    text = re.sub(
        r"\[([^\]]+)\]\([^)]+\)",
        r"\1",
        text,
    )

    # Remove raw URLs from the AI-generated answer.
    text = re.sub(
        r"https?://\S+",
        "",
        text,
        flags=re.IGNORECASE,
    )

    # Replace common encoding artefacts.
    replacements = {
        "Â·": "|",
        "â€¢": "•",
        "â€“": "-",
        "â€”": "-",
        "â€™": "'",
        "â€œ": '"',
        "â€": '"',
        "ðŸ“°": "NewsGenie",
    }

    for old_value, new_value in replacements.items():
        text = text.replace(old_value, new_value)

    # Clean extra spaces before punctuation.
    text = re.sub(
        r"[ \t]+([,.])",
        r"\1",
        text,
    )

    # Limit excessive blank lines.
    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text,
    )

    return text.strip()


def quality_label(score: int) -> str:
    labels = {
        3: "Official",
        2: "Established",
        1: "General web",
        0: "Social/community",
    }

    return labels.get(score, "Unknown")


if "messages" not in st.session_state:
    st.session_state.messages = []


# Display the family verification header image.
image_path = (
    Path(__file__).parent
    / "Image_news.jpg"
)

if image_path.exists():
    st.image(
        str(image_path),
        use_container_width=True,
    )
else:
    st.warning(
        "Header image not found. "
        "Please keep newsgenie-Image_news.jpg "
        "in the same folder as app.py."
    )


# Main application header.
st.markdown(
    """
    <div class="hero">
        <h1>&#128240; NewsGenie</h1>
        <p>
            Your careful AI companion for current news, web research,
            and everyday questions.
        </p>
    </div>

    <div class="credit">
        Designed &amp; developed by D.J.D.
    </div>
    """,
    unsafe_allow_html=True,
)


with st.sidebar:
    st.header("News controls")

    category = st.selectbox(
        "Preferred category",
        [
            "general",
            "technology",
            "finance",
            "sports",
        ],
    )

    st.caption(
        "NewsGenie labels live-source limitations and avoids treating "
        "unverified claims as facts."
    )

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

    settings = get_settings()

    st.divider()

    st.caption(
        f"Live news: "
        f"{'configured' if settings.newsapi_key else 'demo mode'}"
    )

    st.caption(
        f"Web search: "
        f"{'configured' if settings.tavily_api_key else 'not configured'}"
    )

    st.caption(
        f"AI model: "
        f"{'Groq' if settings.groq_api_key else 'fallback mode'}"
    )

    st.caption(
        f"NewsGenie version: {APP_VERSION}"
    )


# Display previous conversation messages.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(
            clean_response(message["content"])
        )


query = st.chat_input(
    "Ask for headlines, research, or a general answer..."
)


if query:
    st.session_state.messages.append(
        {
            "role": "user",
            "content": query,
        }
    )

    with st.chat_message("user"):
        st.markdown(query)

    with st.chat_message("assistant"):
        with st.spinner(
            "Checking sources and preparing your answer..."
        ):
            result = run_newsgenie(
                query,
                category,
                st.session_state.messages[-10:],
            )

        response = clean_response(
            result.get(
                "response",
                "No response was produced.",
            )
        )

        st.markdown(response)

        metadata = result.get(
            "metadata",
            {},
        )

        if metadata:
            evidence_level = metadata.get(
                "evidence_level",
                "Unknown",
            )

            source_count = metadata.get(
                "source_count",
                0,
            )

            official_sources = metadata.get(
                "official_sources",
                0,
            )

            credible_domains = metadata.get(
                "credible_domains",
                0,
            )

            version = metadata.get(
                "version",
                APP_VERSION,
            )

            st.caption(
                f"Evidence: {evidence_level} | "
                f"Sources: {source_count} | "
                f"Official: {official_sources} | "
                f"Credible domains: {credible_domains} | "
                f"NewsGenie {version}"
            )

            sources = metadata.get(
                "sources",
                [],
            )

            if sources:
                with st.expander(
                    "View sources and quality labels"
                ):
                    for source in sources:
                        title = source.get(
                            "title",
                            "Untitled",
                        )

                        url = source.get(
                            "url",
                            "",
                        )

                        publisher = source.get(
                            "publisher",
                            "Unknown publisher",
                        )

                        quality = int(
                            source.get(
                                "quality",
                                0,
                            )
                        )

                        st.markdown(
                            f"**{title}**"
                        )

                        st.caption(
                            f"{publisher} | "
                            f"{quality_label(quality)}"
                        )

                        if url:
                            st.markdown(
                                f"[Open source]({url})"
                            )

        for warning in result.get(
            "warnings",
            [],
        ):
            st.info(warning)

        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": response,
            }
        )


st.divider()

st.caption(
    "NewsGenie is an information assistant. Check linked publisher "
    "sources before making consequential decisions."
)
