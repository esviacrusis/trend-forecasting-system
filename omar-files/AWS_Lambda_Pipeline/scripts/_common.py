"""Shared setup for the local driver scripts: config, paths, AWS session, stack outputs.

Project files outside AWS_Lambda_Pipeline/ are only ever read. Bytecode writing is disabled so importing the
project's Social_Color_Extractions modules does not touch their __pycache__ folders.
"""
from __future__ import annotations

import json
import os
import sys

sys.dont_write_bytecode = True

from pathlib import Path  # noqa: E402

PIPELINE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = PIPELINE_DIR.parent
SRC_DIR = PIPELINE_DIR / "src"
SOCIAL_SRC = PROJECT_ROOT / "Social_Color_Extractions"
STATE_DIR = PIPELINE_DIR / "state"
RUNS_DIR = PIPELINE_DIR / "runs"

CONFIG = json.loads((PIPELINE_DIR / "config.json").read_text(encoding="utf-8"))

os.environ.setdefault("AWS_PROFILE", CONFIG["profile"])
os.environ.setdefault("AWS_DEFAULT_REGION", CONFIG["region"])
os.environ["PIPELINE_BUCKET"] = CONFIG["bucket"]
os.environ.setdefault("SOCIAL_DIR", str(SOCIAL_SRC))

for p in (SRC_DIR, SOCIAL_SRC):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import boto3  # noqa: E402


def stack_outputs(stack_name: str | None = None) -> dict[str, str]:
    cfn = boto3.client("cloudformation")
    stack = cfn.describe_stacks(StackName=stack_name or CONFIG["pipeline_stack"])["Stacks"][0]
    return {o["OutputKey"]: o["OutputValue"] for o in stack.get("Outputs", [])}


def ensure_inside_pipeline(path: Path) -> Path:
    """Guard for every local write: it must land inside AWS_Lambda_Pipeline/."""
    resolved = path.resolve()
    if PIPELINE_DIR not in resolved.parents and resolved != PIPELINE_DIR:
        raise ValueError(f"Refusing to write outside {PIPELINE_DIR}: {resolved}")
    return resolved
