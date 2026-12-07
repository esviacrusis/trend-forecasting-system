"""
Created: October 10, 2026
Purpose: Compare runway trends with social-media signals and engagement.

Change history:
- October 10, 2026: Updated page styling through the shared header so page text is black.
- October 10, 2026: Applied explicit black styling to page headings and body text.
- October 11, 2026 12:54 AM PDT: Applied the landing-page hero-box formatting to the page heading and description.
- October 11, 2026 12:30 PM PDT: Added a scrollable one-row-per-show Vogue runway color list with distinct colors combined per show.
- October 11, 2026 12:35 PM PDT: Styled the runway color table with a white background and black text.
- October 11, 2026 12:37 PM PDT: Added black borders around the runway color table cells and rows.
- October 11, 2026 12:40 PM PDT: Replaced the Streamlit dataframe with a scrollable HTML table to guarantee visible black cell borders.
- October 11, 2026: Added a Twitter / X account list linked to the Twitter platform.
- October 12, 2026: Restricted the Twitter / X table to account, handle, and category columns.
- October 12, 2026: Added an Instagram Accounts table using the same account layout.
- October 12, 2026: Placed Twitter / X before Instagram and added the report-generation form.
"""

import pandas as pd
import streamlit as st

from db import DataProvider
from shared_header import render_shared_header


st.set_page_config(page_title="Trends & Social Signals | The Fashion Agents", layout="wide")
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
        <div class="hero-title">Trends &amp; Social Signals</div>
        <div class="hero-subtitle">
            Compare runway color presence with social-media activity.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=300)
def load_runway_color_shows() -> pd.DataFrame:
    """Load one row per runway show with its distinct colors combined."""
    query = """
        SELECT
            rcp.show_id,
            s.season,
            s.year,
            STRING_AGG(
                DISTINCT c.color_name,
                ', '
                ORDER BY c.color_name
            ) AS colors
        FROM runway_color_presence AS rcp
        JOIN shows AS s
            ON rcp.show_id = s.show_id
        JOIN colors AS c
            ON rcp.color_id = c.color_id
        GROUP BY
            rcp.show_id,
            s.season,
            s.year
        ORDER BY
            s.year,
            s.season,
            rcp.show_id
    """

    provider = DataProvider()
    with provider.get_connection() as conn:
        return pd.read_sql_query(query, conn)


@st.cache_data(ttl=300)
def load_twitter_accounts() -> pd.DataFrame:
    """Load accounts associated with the Twitter platform."""
    query = """
        SELECT
            a.display_name AS account,
            a.handle,
            a.account_category AS category
        FROM accounts AS a
        JOIN platforms AS p
            ON a.platform_id = p.platform_id
        WHERE p.name = 'twitter'
        ORDER BY
            a.account_category,
            a.display_name,
            a.handle
    """

    provider = DataProvider()
    with provider.get_connection() as conn:
        return pd.read_sql_query(query, conn)


@st.cache_data(ttl=300)
def load_instagram_accounts() -> pd.DataFrame:
    """Load accounts associated with the Instagram platform."""
    query = """
        SELECT
            a.display_name AS account,
            a.handle,
            a.account_category AS category
        FROM accounts AS a
        JOIN platforms AS p
            ON a.platform_id = p.platform_id
        WHERE p.name = 'instagram'
        ORDER BY
            a.account_category,
            a.display_name,
            a.handle
    """

    provider = DataProvider()
    with provider.get_connection() as conn:
        return pd.read_sql_query(query, conn)


st.subheader("Vogue Runway Color Shows")
runway_color_shows = load_runway_color_shows()
if runway_color_shows.empty:
    st.info("No Vogue runway color data is available.")
else:
    runway_color_table_html = runway_color_shows.to_html(
        index=False,
        escape=True,
        classes="runway-color-table",
    )
    st.html(
        f"""
        <style>
            .runway-color-table-container {{
                max-height: 420px;
                overflow-y: auto;
                border: 1px solid #000000;
                background: #ffffff;
            }}

            .runway-color-table {{
                width: 100%;
                border-collapse: collapse;
                background: #ffffff;
                color: #000000;
            }}

            .runway-color-table th,
            .runway-color-table td {{
                padding: 0.5rem 0.75rem;
                border: 1px solid #000000;
                background: #ffffff;
                color: #000000;
                text-align: left;
            }}

            .runway-color-table th {{
                font-weight: 600;
                position: sticky;
                top: 0;
                z-index: 1;
            }}
        </style>
        <div class="runway-color-table-container">
            {runway_color_table_html}
        </div>
        """
    )


st.subheader("Twitter / X Accounts")
twitter_accounts = load_twitter_accounts()
if twitter_accounts.empty:
    st.info("No Twitter / X accounts are available.")
else:
    # Keep the rendered table limited to the visible account fields, even if
    # an older cached result still contains a platform column.
    twitter_accounts = twitter_accounts.loc[:, ["account", "handle", "category"]]
    twitter_accounts_table_html = twitter_accounts.to_html(
        index=False,
        escape=True,
        classes="twitter-accounts-table",
    )
    st.html(
        f"""
        <style>
            .twitter-accounts-table-container {{
                max-height: 420px;
                overflow-y: auto;
                border: 1px solid #000000;
                background: #ffffff;
            }}

            .twitter-accounts-table {{
                width: 100%;
                border-collapse: collapse;
                background: #ffffff;
                color: #000000;
            }}

            .twitter-accounts-table th,
            .twitter-accounts-table td {{
                padding: 0.5rem 0.75rem;
                border: 1px solid #000000;
                background: #ffffff;
                color: #000000;
                text-align: left;
            }}

            .twitter-accounts-table th {{
                font-weight: 600;
                position: sticky;
                top: 0;
                z-index: 1;
            }}
        </style>
        <div class="twitter-accounts-table-container">
            {twitter_accounts_table_html}
        </div>
        """
    )

    st.subheader("Generate Color Trend and Twitter Social Media Report")
    st.markdown(
        """
        <style>
            div[data-testid="stForm"] div[data-testid="stTextInput"] {
                width: 400px;
                max-width: 100%;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
    with st.form("twitter_report_form"):
        report_name = st.text_input(
            "Trend and Twitter Social Media Report Name",
            placeholder="Enter report name",
        )
        generate_report = st.form_submit_button("Generate Report")

    if generate_report:
        if report_name.strip():
            st.success(f"Report '{report_name.strip()}' is ready to be generated.")
        else:
            st.warning("Enter a report name before generating the report.")


st.markdown(
    "<hr style='border: 0; border-top: 1px solid #000000; margin: 2rem 0;'>",
    unsafe_allow_html=True,
)

st.subheader("Instagram Accounts")
instagram_accounts = load_instagram_accounts()
if instagram_accounts.empty:
    st.info("No Instagram accounts are available.")
else:
    instagram_accounts = instagram_accounts.loc[:, ["account", "handle", "category"]]
    instagram_accounts_table_html = instagram_accounts.to_html(
        index=False,
        escape=True,
        classes="instagram-accounts-table",
    )
    st.html(
        f"""
        <style>
            .instagram-accounts-table-container {{
                max-height: 420px;
                overflow-y: auto;
                border: 1px solid #000000;
                background: #ffffff;
            }}

            .instagram-accounts-table {{
                width: 100%;
                border-collapse: collapse;
                background: #ffffff;
                color: #000000;
            }}

            .instagram-accounts-table th,
            .instagram-accounts-table td {{
                padding: 0.5rem 0.75rem;
                border: 1px solid #000000;
                background: #ffffff;
                color: #000000;
                text-align: left;
            }}

            .instagram-accounts-table th {{
                font-weight: 600;
                position: sticky;
                top: 0;
                z-index: 1;
            }}
        </style>
        <div class="instagram-accounts-table-container">
            {instagram_accounts_table_html}
        </div>
        """
    )
