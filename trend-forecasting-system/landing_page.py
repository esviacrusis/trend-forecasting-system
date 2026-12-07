import streamlit as st
from pathlib import Path
from html import escape

from assistant_service import answer_user_question, detect_report_intent
from db import DataProvider
from report_mockup import get_report_template, report_link

st.set_page_config(page_title="The Fashion Agents", layout="wide")

LOGO_PATH = Path(__file__).parent / "assets" / "TheFashionAgentsLogo.png"

# ---------- Simple page state for top navigation ----------
if "active_menu" not in st.session_state:
    st.session_state.active_menu = "HOME"


def set_menu(menu_name: str) -> None:
    st.session_state.active_menu = menu_name


# ---------- Basic styling ----------
st.markdown(
    """
    <style>
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        [data-testid="stMainBlockContainer"],
        section[data-testid="stSidebar"] {
            background-color: #ffffff;
        }

        .main,
        .block-container {
            background-color: #ffffff;
        }

        .main {
            padding-top: 0.5rem;
        }

        .hero-box {
            background: linear-gradient(135deg, #0f172a, #1e293b);
            color: white;
            padding: 3rem 2.5rem;
            border-radius: 20px;
            margin-top: 1rem;
            margin-bottom: 1.5rem;
        }

        .hero-title {
            font-size: 2.8rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
        }

        .hero-subtitle {
            font-size: 1.1rem;
            opacity: 0.9;
            line-height: 1.6;
        }

        .top-gap {
            height: 0.4rem;
        }

        .brand-row {
            min-height: 5rem;
            margin-bottom: 0.25rem;
        }

        div[data-testid="stImage"] {
            display: flex;
            justify-content: flex-start;
        }

        div.stButton > button {
            min-height: 3.25rem;
            font-size: 18px;
            font-weight: 600;
            white-space: normal;
            background-color: #ffffff;
            color: #000000;
            border: 2px solid #000000;
            border-radius: 8px;
        }

        div.stButton > button:hover,
        div.stButton > button:focus,
        div.stButton > button:active {
            background-color: #ffffff;
            color: #000000;
            border-color: #000000;
        }

        .assistant-card {
            background: #f8fafc;
            border: 1px solid #cbd5e1;
            border-radius: 18px;
            padding: 1.25rem;
            max-width: 760px;
            margin: 1.5rem auto 0;
        }

        .assistant-title {
            color: #0f172a;
            font-size: 1.35rem;
            font-weight: 700;
            margin-bottom: 0.25rem;
        }

        .assistant-subtitle {
            color: #475569;
            margin-bottom: 1rem;
        }

        div[data-testid="stChatMessage"] {
            max-width: 760px;
            margin-left: auto;
            margin-right: auto;
        }

        div[data-testid="stChatInput"] {
            max-width: 760px;
            margin-left: auto;
            margin-right: auto;
        }

        .report-preview-heading,
        .report-preview-content {
            max-width: 760px;
            margin-left: auto;
            margin-right: auto;
        }

        .report-preview-heading {
            color: #0f172a;
            font-size: 1.05rem;
            font-weight: 700;
            margin-top: 1.25rem;
            margin-bottom: 0.65rem;
        }

        .report-preview-content {
            background: #f0f6fc;
            border: 1px solid #b8cde0;
            border-radius: 0.5rem;
            color: #172033;
            padding: 0.85rem 1rem;
            line-height: 1.55;
        }

        .report-preview-content strong {
            color: #0f172a;
        }

    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Brand mark ----------
logo_col, logo_spacer = st.columns([1.4, 6.6])
with logo_col:
    st.image(str(LOGO_PATH), width=280)


# ---------- Top navigation ----------
c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    if st.button("HOME", use_container_width=True):
        st.switch_page("landing_page.py")
with c2:
    if st.button("TRENDS", use_container_width=True):
        st.switch_page("pages/trends.py")
with c3:
    if st.button("TRENDS & SOCIAL SIGNALS", use_container_width=True):
        st.switch_page("pages/trendsandsocialsignals.py")
with c4:
    if st.button("FORECAST", use_container_width=True):
        st.switch_page("pages/trendforecast.py")
with c5:
    if st.button("LIBRARY", use_container_width=True):
        st.switch_page("pages/library.py")

st.markdown('<div class="top-gap"></div>', unsafe_allow_html=True)

active = st.session_state.active_menu




# ---------- Shared header ----------
st.markdown(
    """
    <div class="hero-box">
    </div>
    """,
    unsafe_allow_html=True,
)


# --------- Data provider ----------
data_provider = DataProvider()



# ---------- Page content ----------
if active == "HOME":
    if "assistant_messages" not in st.session_state:
        st.session_state.assistant_messages = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I can answer questions using the project's trends, forecasts, "
                    "and social-signal data."
                ),
            }
        ]

    st.markdown(
        """
        <div class="assistant-card">
            <div class="assistant-title">Fashion Trend Assistant</div>
            <div class="assistant-subtitle">
                Ask about colors, forecasts, social signals, or the evidence behind a prediction.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for message in st.session_state.assistant_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input(
        "Ask about trends, forecasts, colors, or social signals...",
        key="assistant_prompt",
    )
    submitted_prompt = prompt
    if submitted_prompt:
        st.session_state.assistant_messages.append(
            {"role": "user", "content": submitted_prompt}
        )
        with st.chat_message("user"):
            st.markdown(submitted_prompt)

        response = answer_user_question(submitted_prompt)
        st.session_state.assistant_messages.append(
            {"role": "assistant", "content": response}
        )
        with st.chat_message("assistant"):
            st.markdown(response)

        report_intent = detect_report_intent(submitted_prompt)
        if report_intent is not None:
            st.session_state.pending_report_intent = report_intent

    pending_report = st.session_state.get("pending_report_intent")
    if pending_report is not None:
        template = get_report_template(pending_report.template_key)
        st.markdown('<div class="report-preview-heading">Report Preview</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="report-preview-content">'
            f'<strong>{escape(pending_report.label)}</strong><br><br>'
            f'Word reference: <code>{escape(template["filename"])}</code><br><br>'
            f'Sections: {escape(", ".join(template["sections"]))}'
            f'</div>',
            unsafe_allow_html=True,
        )
        action_spacer_left, action_area, action_spacer_right = st.columns([1, 3, 1])
        with action_area:
            report_link(
                "See Report ↗",
                template_key=pending_report.template_key,
                title=pending_report.title,
                conversation=st.session_state.assistant_messages,
                key="pending_report_link",
            )

elif active == "TRENDS":
    st.subheader("Trend Tracker")
    st.info("Runway-derived color trends will be displayed here.")

elif active == "TRENDS & SOCIAL SIGNALS":
    st.subheader("Trends & Social Signals")
    st.info("Compare runway color presence with social-media mentions, sentiment, velocity, and persistence.")

elif active == "FORECAST":
    st.subheader("Forecast")
    st.info("Model-generated color forecasts and adoption curves will be displayed here.")

elif active == "LIBRARY":
    st.subheader("Library")
    st.info("Use this area for runway images, saved analyses, reports, and reference materials.")
