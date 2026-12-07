"""
Created: October 10, 2026
Purpose: Run the prediction-only model workflow and display forecast results.

Change history:
- October 10, 2026: Updated page styling through the shared header so page text is black.
- October 10, 2026: Applied explicit black styling to page headings and body text.
- October 11, 2026 12:54 AM PDT: Applied the landing-page hero-box formatting to the page heading and description.
- October 18, 2026: Added the read-only Step 5 UI-assisted local Lambda invocation workflow.
- October 21, 2026: Added deployed AWS Lambda invocation as the default read-only execution path.
"""

import json
import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

import lambda_handler as prediction_handler
from config import Config
from shared_header import render_shared_header


st.set_page_config(page_title="Forecast | The Fashion Agents", layout="wide")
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
        <div class="hero-title">Forecast</div>
        <div class="hero-subtitle">
            Model-generated color forecasts and adoption-curve classifications.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

@st.cache_data(ttl=300)
def load_prediction_scopes() -> pd.DataFrame:
    """Load available season/year choices without changing database state."""
    import psycopg2

    query = """
        SELECT DISTINCT season, year
        FROM engineered_features
        ORDER BY year, season
    """
    with psycopg2.connect(**Config.from_env().db_connection_params()) as conn:
        return pd.read_sql_query(query, conn)


def load_engineered_feature_scope(season: str, year: int) -> pd.DataFrame:
    """Load the records that will be sent to the prediction handler."""
    import psycopg2

    query = """
        SELECT
            ef.feature_id,
            ef.color_id,
            c.color_name,
            ef.season,
            ef.year,
            ef.runway_looks_with_color,
            ef.runway_prominence_score,
            ef.editorial_mention_count,
            ef.editorial_weighted_score,
            ef.twitter_weighted_engagement,
            ef.instagram_weighted_engagement,
            ef.cross_platform_coverage,
            ef.avg_velocity_score,
            ef.avg_persistence_score,
            ef.google_trends_avg_index,
            ef.google_trends_acceleration,
            ef.time_to_peak_days,
            ef.features_json
        FROM engineered_features AS ef
        JOIN colors AS c
          ON c.color_id = ef.color_id
        WHERE ef.season = %s
          AND ef.year = %s
        ORDER BY c.color_name
    """
    with psycopg2.connect(**Config.from_env().db_connection_params()) as conn:
        return pd.read_sql_query(query, conn, params=(season, year))


def available_local_artifacts() -> list[str]:
    candidates = [
        Path("artifacts/trend_model_test.joblib"),
        Path("artifacts/trend_model.joblib"),
    ]
    return [str(path) for path in candidates if path.exists()]


def invoke_deployed_lambda(records: list[dict]) -> tuple[int, dict]:
    """Invoke the deployed prediction Lambda without writing database rows."""
    import boto3

    function_name = os.getenv(
        "LAMBDA_FUNCTION_NAME", "capstone-lambda-trend-forecast-model"
    )
    region = (
        os.getenv("LAMBDA_AWS_REGION")
        or os.getenv("AWS_REGION")
        or os.getenv("AWS_DEFAULT_REGION")
        or "us-east-1"
    )
    client = boto3.client("lambda", region_name=region)
    invocation = client.invoke(
        FunctionName=function_name,
        InvocationType="RequestResponse",
        Payload=json.dumps({"records": records}, default=str).encode("utf-8"),
    )
    raw_payload = invocation["Payload"].read()
    response = json.loads(raw_payload or "{}")
    if invocation.get("FunctionError"):
        raise RuntimeError(response.get("error", response))

    status_code = int(response.get("statusCode", 500))
    body = response.get("body", {})
    if isinstance(body, str):
        body = json.loads(body)
    if not isinstance(body, dict):
        raise ValueError("Lambda response body must be a JSON object")
    return status_code, body


st.info(
    "Step 5 is a read-only prediction test. Select a season and year, invoke "
    "the deployed prediction-only Lambda, and review the results without writing "
    "to model_predictions."
)

st.subheader("UI-Assisted Lambda Invocation")

try:
    scopes_df = load_prediction_scopes()
except Exception as exc:
    st.error(f"Could not load prediction scopes from engineered_features: {exc}")
    st.stop()

if scopes_df.empty:
    st.warning("No engineered-feature season/year records are available.")
    st.stop()

scope_options = [
    (str(row.season), int(row.year))
    for row in scopes_df.itertuples(index=False)
]
artifact_options = available_local_artifacts()

selected_scope = st.selectbox(
    "Season and year",
    options=scope_options,
    format_func=lambda value: f"{value[0]} {value[1]}",
)
selected_season, selected_year = selected_scope

try:
    selected_scope_df = load_engineered_feature_scope(selected_season, selected_year)
except Exception as exc:
    st.error(f"Could not load engineered features for the selected scope: {exc}")
    st.stop()

if selected_scope_df.empty:
    st.warning("No engineered-feature rows were found for the selected scope.")
    st.stop()

execution_mode = st.selectbox(
    "Execution mode",
    options=["AWS Lambda (deployed)", "Local handler (developer test)"],
)

selected_artifact = None
if execution_mode == "AWS Lambda (deployed)":
    st.caption(
        "Function: "
        f"{os.getenv('LAMBDA_FUNCTION_NAME', 'capstone-lambda-trend-forecast-model')} | "
        "Artifact: models/model3_rf_proxylabel_v2/trend_model_test.joblib"
    )
else:
    if not artifact_options:
        st.warning("No local .joblib artifact was found in the artifacts directory.")
        st.stop()
    selected_artifact = st.selectbox("Local model artifact", options=artifact_options)

with st.form("prediction_invocation_form"):
    selected_colors = st.multiselect(
        "Optional color filter",
        options=sorted(selected_scope_df["color_name"].dropna().unique()),
        default=[],
    )
    invoke_prediction = st.form_submit_button("Preview and Invoke Prediction")

if invoke_prediction:
    try:
        scope_df = selected_scope_df.copy()
        if selected_colors:
            scope_df = scope_df[scope_df["color_name"].isin(selected_colors)].copy()

        if scope_df.empty:
            st.warning("The selected color filter returned no records.")
            st.stop()

        st.write("Engineered-feature records selected for prediction")
        st.dataframe(
            scope_df[["color_id", "color_name", "season", "year"]],
            use_container_width=True,
        )

        records = scope_df.to_dict(orient="records")
        if execution_mode == "AWS Lambda (deployed)":
            response_status, response_payload = invoke_deployed_lambda(records)
            artifact_version = response_payload.get("model_version", "unknown")
            st.caption(f"Deployed artifact: {artifact_version}")
        else:
            os.environ["MODEL_ARTIFACT_PATH"] = selected_artifact
            os.environ.pop("MODEL_ARTIFACT_S3_KEY", None)
            prediction_handler._load_artifact_cached.cache_clear()
            artifact = prediction_handler.load_artifact()
            st.caption(
                f"Validated artifact: {artifact.get('artifact_version')} | "
                f"features: {len(artifact.get('feature_columns', []))}"
            )
            response = prediction_handler.lambda_handler({"records": records}, None)
            response_status = response["statusCode"]
            response_payload = json.loads(response["body"])

        if response_status != 200:
            st.error(response_payload.get("error", "Prediction failed."))
            st.stop()

        prediction_df = pd.DataFrame(response_payload["predictions"])
        prediction_df = prediction_df.sort_values(
            "probability_high_impact", ascending=False
        )

        st.success(
            f"Prediction completed for {response_payload['prediction_count']} record(s). "
            "No database write was performed."
        )
        st.subheader("Prediction Results")
        st.dataframe(prediction_df, use_container_width=True)

        left, right = st.columns(2)
        with left:
            st.subheader("High-Impact Probability")
            probability_chart = px.bar(
                prediction_df,
                x="probability_high_impact",
                y="color_name",
                orientation="h",
                color="probability_high_impact",
                color_continuous_scale="Blues",
                labels={
                    "probability_high_impact": "Probability",
                    "color_name": "Color",
                },
            )
            probability_chart.update_layout(yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(probability_chart, use_container_width=True)

        with right:
            st.subheader("Adoption-Curve Distribution")
            curve_counts = (
                prediction_df["predicted_adoption_curve"]
                .value_counts()
                .rename_axis("adoption_curve")
                .reset_index(name="count")
            )
            curve_chart = px.bar(
                curve_counts,
                x="adoption_curve",
                y="count",
                color="adoption_curve",
                labels={"adoption_curve": "Adoption curve", "count": "Colors"},
            )
            st.plotly_chart(curve_chart, use_container_width=True)
    except Exception as exc:
        st.error(f"Prediction workflow failed: {exc}")
