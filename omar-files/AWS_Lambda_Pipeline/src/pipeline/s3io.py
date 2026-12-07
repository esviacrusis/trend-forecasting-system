"""S3 helpers. Writes can only target the pipeline bucket (PIPELINE_BUCKET) under layout.WRITABLE_PREFIXES;
reads may also use the read-only source bucket."""
from __future__ import annotations

import gzip
import io
import os
from typing import Iterator

import boto3
import pandas as pd
from botocore.config import Config
from botocore.exceptions import ClientError

from .layout import WRITABLE_PREFIXES

_client = None


def client():
    global _client
    if _client is None:
        _client = boto3.client("s3", config=Config(retries={"max_attempts": 10, "mode": "adaptive"},
                                                   max_pool_connections=32))
    return _client


def pipeline_bucket() -> str:
    return os.environ["PIPELINE_BUCKET"]


def read_bytes(key: str, bucket: str | None = None) -> bytes:
    return client().get_object(Bucket=bucket or pipeline_bucket(), Key=key)["Body"].read()


def read_csv(key: str, bucket: str | None = None, **kwargs) -> pd.DataFrame:
    data = read_bytes(key, bucket)
    if key.endswith(".gz"):
        data = gzip.decompress(data)
    return pd.read_csv(io.BytesIO(data), encoding="utf-8-sig", **kwargs)


def exists(key: str, bucket: str | None = None) -> bool:
    try:
        client().head_object(Bucket=bucket or pipeline_bucket(), Key=key)
        return True
    except ClientError as exc:
        if exc.response["Error"]["Code"] in ("404", "NoSuchKey", "NotFound"):
            return False
        raise


def list_keys(prefix: str, suffix: str = "", bucket: str | None = None) -> Iterator[str]:
    paginator = client().get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=bucket or pipeline_bucket(), Prefix=prefix):
        for obj in page.get("Contents", []):
            if obj["Key"].endswith(suffix):
                yield obj["Key"]


def _check_writable(key: str) -> None:
    if not key.startswith(WRITABLE_PREFIXES):
        raise ValueError(f"Refusing to write outside {WRITABLE_PREFIXES}: {key}")


def write_bytes(key: str, data: bytes, content_type: str, **extra) -> None:
    _check_writable(key)
    client().put_object(Bucket=pipeline_bucket(), Key=key, Body=data, ContentType=content_type, **extra)


def csv_bytes(frame: pd.DataFrame, gz: bool) -> bytes:
    data = frame.to_csv(index=False).encode("utf-8")
    return gzip.compress(data, mtime=0) if gz else data


def write_csv(frame: pd.DataFrame, key: str) -> None:
    gz = key.endswith(".gz")
    write_bytes(key, csv_bytes(frame, gz), "application/gzip" if gz else "text/csv")
