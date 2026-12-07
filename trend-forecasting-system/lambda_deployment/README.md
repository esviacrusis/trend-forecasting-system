# Lambda deployment package preparation

This directory prepares the prediction-only Lambda as a container image. The
current model stack includes pandas, NumPy, and scikit-learn, so a container
image is preferred over a conventional ZIP package for the first deployment.

The image contains:

- `lambda_handler.py`
- `model_pipeline_common.py`
- pinned prediction dependencies

The trained `.joblib` artifact is intentionally not bundled into the image.
The handler loads it from S3 using these Lambda environment variables:

- `AWS_DEFAULT_REGION=us-east-1`
- `S3_BUCKET=sake-trend-forecast-capstone-2026`
- `MODEL_ARTIFACT_S3_KEY=models/model3_rf_proxylabel_v2/trend_model_test.joblib`

The handler is prediction-only. It does not connect to PostgreSQL or write to
`model_predictions`.

## Local preparation checks

From the repository root:

```bash
python -m py_compile lambda_deployment/lambda_handler.py lambda_deployment/model_pipeline_common.py
```

The local test event is in `event.json`. Actual Docker build, ECR upload, and
Lambda deployment are separate approved steps.
