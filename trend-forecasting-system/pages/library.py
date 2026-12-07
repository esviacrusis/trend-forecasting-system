"""
Created: October 10, 2026
Purpose: Provide access to runway images, saved analyses, reports, and references.

Change history:
- October 10, 2026: Updated page styling through the shared header so page text is black.
- October 10, 2026: Applied explicit black styling to page headings and body text.
- October 11, 2026 12:54 AM PDT: Applied the landing-page hero-box formatting to the page heading and description.
"""

import streamlit as st

from shared_header import render_shared_header


st.set_page_config(page_title="Library | The Fashion Agents", layout="wide")
render_shared_header()

st.markdown(
    """
    <style>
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
    </style>
    <div class="hero-box">
        <div class="hero-title">Library</div>
        <div class="hero-subtitle">
            Runway assets, saved analyses, reports, and project references.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.subheader("Project Library")
uploaded_file = st.file_uploader(
    "Upload an image or PDF for review",
    type=["png", "jpg", "jpeg", "webp", "pdf"],
)

if uploaded_file is not None:
    st.write(f"Selected file: **{uploaded_file.name}**")
    if uploaded_file.type.startswith("image/"):
        st.image(uploaded_file, use_container_width=True)
else:
    st.info("Uploaded runway references and reports will appear here.")
