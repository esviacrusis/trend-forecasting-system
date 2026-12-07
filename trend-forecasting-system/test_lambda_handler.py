"""Local smoke tests for the prediction-only Lambda handler."""

import json
import os
import unittest
from pathlib import Path

import lambda_handler
from model_pipeline_common import FEATURE_COLUMNS, MODEL_VERSION


class LambdaHandlerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artifact_path = Path("artifacts/trend_model_test.joblib")
        if not cls.artifact_path.exists():
            raise unittest.SkipTest(f"Missing local test artifact: {cls.artifact_path}")
        os.environ["MODEL_ARTIFACT_PATH"] = str(cls.artifact_path)
        os.environ.pop("MODEL_ARTIFACT_S3_KEY", None)
        lambda_handler._load_artifact_cached.cache_clear()

    def test_single_record_direct_invocation(self):
        event = {
            "record": {
                "color_id": 1,
                "season": "SS",
                "year": 2025,
                **{column: 0.0 for column in FEATURE_COLUMNS},
                "features_json": {},
            }
        }
        response = lambda_handler.lambda_handler(event, None)
        self.assertEqual(response["statusCode"], 200)
        payload = json.loads(response["body"])
        self.assertEqual(payload["model_version"], MODEL_VERSION)
        self.assertEqual(payload["prediction_count"], 1)
        self.assertIn("predicted_label", payload["predictions"][0])
        self.assertIn("predicted_adoption_curve", payload["predictions"][0])

    def test_api_gateway_body_with_multiple_records(self):
        record = {column: 0.0 for column in FEATURE_COLUMNS}
        event = {"body": json.dumps({"records": [record, record]})}
        response = lambda_handler.lambda_handler(event, None)
        self.assertEqual(response["statusCode"], 200)
        payload = json.loads(response["body"])
        self.assertEqual(payload["prediction_count"], 2)


if __name__ == "__main__":
    unittest.main()
