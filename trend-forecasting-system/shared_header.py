"""
Created: October 10, 2026
Purpose: Provide the shared logo, styling, and navigation header for all Streamlit pages.

Change history:
- October 10, 2026: Set shared page text, captions, labels, and alert text to black for readability.
- October 10, 2026: Added explicit selectors for Streamlit title and subheader components.
- October 11, 2026: Replaced Markdown CSS injection with st.html for reliable component styling.
"""

from pathlib import Path

import streamlit as st


LOGO_PATH = Path(__file__).parent / "assets" / "TheFashionAgentsLogo.png"


def render_shared_header() -> None:
    """Render the common page header and route menu buttons to each Streamlit page."""
    st.html(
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

            .stMarkdown,
            .stMarkdown p,
            .stMarkdown span,
            [data-testid="stHeading"] *,
            h1, h2, h3, h4, h5, h6,
            [data-testid="stCaptionContainer"],
            [data-testid="stCaptionContainer"] *,
            [data-testid="stWidgetLabel"],
            [data-testid="stWidgetLabel"] *,
            [data-testid="stAlert"] * {
                color: #000000 !important;
            }

            .main {
                padding-top: 0.5rem;
            }

            div[data-testid="stImage"] {
                display: flex;
                justify-content: flex-start;
            }

            [data-testid="stButton"] button,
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

            [data-testid="stButton"] button:hover,
            [data-testid="stButton"] button:focus,
            [data-testid="stButton"] button:active,
            div.stButton > button:hover,
            div.stButton > button:focus,
            div.stButton > button:active {
                background-color: #ffffff;
                color: #000000;
                border-color: #000000;
            }
        </style>
        """,
    )

    logo_col, logo_spacer = st.columns([1.4, 6.6])
    with logo_col:
        st.image(str(LOGO_PATH), width=280)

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

    st.markdown('<div style="height: 0.4rem;"></div>', unsafe_allow_html=True)
