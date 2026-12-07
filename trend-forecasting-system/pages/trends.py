"""
Created: October 10, 2026
Purpose: Display runway-derived color trends and historical trend patterns.

Change history:
- October 10, 2026: Updated page styling through the shared header so page text is black.
- October 10, 2026: Applied explicit black styling to page headings and body text.
- October 11, 2026: Added scrollable database-backed designer selection and transfer lists.
- October 11, 2026: Added black list-container outlines and moved transfer controls between the lists.
- October 11, 2026: Strengthened list-container borders with border color, inset shadow, and outline rules.
- October 11, 2026: Replaced Markdown CSS injection with st.html for reliable black container outlines.
- October 11, 2026: Added explicit container keys and key-based black border styling.
- October 11, 2026: Slimmed list borders, narrowed designer panels, and reduced transfer-control button sizes.
- October 11, 2026: Restored transfer-control button sizing and removed extra border effects for a true 1px outline.
- October 11, 2026: Added alternating light-gray row backgrounds to the populated designer lists.
- October 11, 2026: Extended alternating row backgrounds across the full list rows and restyled checkboxes with white fills and black outlines.
- October 11, 2026 12:41 AM PDT: Removed outlines from individual brand rows while preserving the checkbox outline and container styling.
"""

import streamlit as st

from db import DataProvider
from shared_header import render_shared_header


st.set_page_config(page_title="Trends | The Fashion Agents", layout="wide")
render_shared_header()

st.title("Trends")
st.caption("Runway-derived color trends from Vogue fashion-show data.")

st.info(
    "This page is reserved for trend exploration, including color presence, "
    "seasonal movement, prominence, velocity, and persistence."
)

st.subheader("Trends")


@st.cache_data(ttl=300)
def load_designers() -> list[str]:
    """Load unique designer/brand names from the database brands table."""
    _, brands_df = DataProvider().get_brands()
    if brands_df.empty or "brand_name" not in brands_df.columns:
        return []
    return sorted(
        brands_df["brand_name"]
        .dropna()
        .astype(str)
        .str.strip()
        .loc[lambda values: values != ""]
        .unique()
        .tolist()
    )


designers = load_designers()

if "selected_designers" not in st.session_state:
    st.session_state.selected_designers = []

st.session_state.selected_designers = [
    designer
    for designer in st.session_state.selected_designers
    if designer in designers
]

available_designers = [
    designer
    for designer in designers
    if designer not in st.session_state.selected_designers
]

st.html(
    """
    <style>
        .st-key-available_designer_list,
        .st-key-selected_designer_list {
            border: 1px solid #000000 !important;
            border-color: #000000 !important;
            border-radius: 8px !important;
        }

        .st-key-available_designer_list div[data-testid="stCheckbox"],
        .st-key-selected_designer_list div[data-testid="stCheckbox"] {
            padding: 0 !important;
            margin: 0 !important;
        }

        .st-key-available_designer_list div[data-testid="stCheckbox"]:nth-of-type(odd) > label,
        .st-key-selected_designer_list div[data-testid="stCheckbox"]:nth-of-type(odd) > label {
            background-color: #f2f2f2 !important;
        }

        .st-key-available_designer_list div[data-testid="stCheckbox"]:nth-of-type(even) > label,
        .st-key-selected_designer_list div[data-testid="stCheckbox"]:nth-of-type(even) > label {
            background-color: #ffffff !important;
        }

        .st-key-available_designer_list div[data-testid="stCheckbox"] > label,
        .st-key-selected_designer_list div[data-testid="stCheckbox"] > label {
            width: 100% !important;
            box-sizing: border-box !important;
            padding: 0.5rem !important;
            margin: 0 !important;
            border: none !important;
            outline: none !important;
            box-shadow: none !important;
        }

        .st-key-available_designer_list div[data-testid="stCheckbox"] [data-baseweb="checkbox"] > div,
        .st-key-selected_designer_list div[data-testid="stCheckbox"] [data-baseweb="checkbox"] > div {
            background-color: #ffffff !important;
            border: 1px solid #000000 !important;
            box-shadow: none !important;
        }

        .st-key-available_designer_list div[data-testid="stCheckbox"] [data-baseweb="checkbox"] svg,
        .st-key-selected_designer_list div[data-testid="stCheckbox"] [data-baseweb="checkbox"] svg {
            color: #000000 !important;
            fill: #000000 !important;
        }
    </style>
    """
)

left_column, controls_column, right_column = st.columns([0.85, 0.22, 0.85])

with left_column:
    st.markdown("### Designers")
    st.caption(f"{len(available_designers)} available designer(s)")

    with st.container(
        height=420,
        border=True,
        key="available_designer_list",
    ):
        if not available_designers:
            st.info("All available designers have been selected.")
        else:
            for designer in available_designers:
                st.checkbox(
                    designer,
                    key=f"available_designer_{designer}",
                )

with controls_column:
    st.markdown("<div style='height: 9rem;'></div>", unsafe_allow_html=True)

    if st.button("Transfer →", key="transfer_designers", width="stretch", help="Transfer selected designers"):
        selected = [
            designer
            for designer in available_designers
            if st.session_state.get(f"available_designer_{designer}", False)
        ]
        st.session_state.selected_designers.extend(selected)
        for designer in selected:
            st.session_state.pop(f"available_designer_{designer}", None)
        st.rerun()

    if st.button("← Remove", key="remove_designers", width="stretch", help="Remove selected designers"):
        removed = [
            designer
            for designer in st.session_state.selected_designers
            if st.session_state.get(f"selected_designer_{designer}", False)
        ]
        st.session_state.selected_designers = [
            designer
            for designer in st.session_state.selected_designers
            if designer not in removed
        ]
        for designer in removed:
            st.session_state.pop(f"selected_designer_{designer}", None)
        st.rerun()

with right_column:
    st.markdown("### Selected Designers")
    st.caption(f"{len(st.session_state.selected_designers)} selected designer(s)")

    with st.container(
        height=420,
        border=True,
        key="selected_designer_list",
    ):
        if not st.session_state.selected_designers:
            st.info("Select designers from the list on the left.")
        else:
            for designer in st.session_state.selected_designers:
                st.checkbox(
                    designer,
                    key=f"selected_designer_{designer}",
                )

