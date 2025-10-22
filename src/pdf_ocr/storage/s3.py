"""S3 implementation for :class:`ObjectStorage`."""

from __future__ import annotations

from typing import Any

import boto3
from botocore.client import BaseClient

from ..settings import Settings
from .base import ObjectStorage


class S3ObjectStorage(ObjectStorage):
    """Small wrapper around boto3 for storing artefacts."""

    def __init__(self, settings: Settings) -> None:
        session = boto3.session.Session()
        kwargs: dict[str, Any] = {
            "service_name": "s3",
            "region_name": settings.s3_region,
        }
        if settings.s3_endpoint:
            kwargs["endpoint_url"] = settings.s3_endpoint
        if settings.s3_access_key and settings.s3_secret_key:
            kwargs["aws_access_key_id"] = settings.s3_access_key
            kwargs["aws_secret_access_key"] = settings.s3_secret_key
        self._client: BaseClient = session.client(**kwargs)
        self._bucket = settings.s3_bucket

    def put_object(self, key: str, data: bytes, content_type: str) -> None:
        self._client.put_object(Bucket=self._bucket, Key=key, Body=data, ContentType=content_type)

    def get_object(self, key: str) -> bytes:
        response = self._client.get_object(Bucket=self._bucket, Key=key)
        return response["Body"].read()

    def delete_object(self, key: str) -> None:
        self._client.delete_object(Bucket=self._bucket, Key=key)
