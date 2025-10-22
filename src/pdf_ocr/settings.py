"""Application configuration for the DeepSeek-OCR service."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import BaseSettings, Field, validator


QualityTier = Literal["conservative", "balanced", "aggressive"]


class Settings(BaseSettings):
    """Centralised configuration values.

    The defaults are conservative to ensure the service can boot in most
    environments. Sensitive fields are left unspecified and are expected to be
    provided through environment variables in real deployments.
    """

    environment: str = Field("development", description="Deployment environment name")
    quality_tier: QualityTier = Field(
        "conservative",
        description="Default quality tier used when clients do not specify one.",
    )
    max_upload_mb: int = Field(200, description="Maximum upload size in megabytes")
    max_pages: int = Field(200, description="Maximum number of pages per job")
    pdf_dpi_conservative: int = Field(300, description="Raster DPI for conservative tier")
    pdf_dpi_balanced: int = Field(240, description="Raster DPI for balanced tier")
    pdf_dpi_aggressive: int = Field(200, description="Raster DPI for aggressive tier")
    fallback_ocr_enabled: bool = Field(True, description="Enable fallback OCR engine")
    result_formats: str = Field(
        "text,markdown,json",
        description="Comma separated list of enabled result formats.",
    )
    retention_hours: int = Field(48, description="Default retention period for artefacts")
    s3_bucket: str = Field("pdf-ocr", description="Bucket used for storing artefacts")
    s3_endpoint: str | None = Field(
        None, description="Optional custom endpoint for S3 compatible storage"
    )
    s3_region: str = Field("us-east-1", description="S3 region name")
    s3_access_key: str | None = Field(None, description="S3 access key")
    s3_secret_key: str | None = Field(None, description="S3 secret key")
    redis_url: str = Field("redis://localhost:6379/0", description="Redis connection URI")
    metrics_namespace: str = Field("pdf_ocr", description="Metrics namespace prefix")
    otlp_endpoint: str | None = Field(
        None, description="OpenTelemetry collector endpoint for traces"
    )
    allow_cpu_fallback: bool = Field(
        False,
        description="Allow running without a Pascal GPU (used for development/tests).",
    )
    queue_max_length: int = Field(
        100,
        description="Maximum length of the Redis queue before new jobs are rejected.",
    )
    job_ttl_seconds: int = Field(60 * 60 * 6, description="Time-to-live for queued jobs")
    retention_janitor_interval: int = Field(
        60 * 15, description="Interval in seconds for running the retention janitor"
    )

    class Config:
        env_prefix = "PDF_OCR_"
        case_sensitive = False

    @property
    def enabled_result_formats(self) -> set[str]:
        return {fmt.strip() for fmt in self.result_formats.split(",") if fmt.strip()}

    @validator("quality_tier")
    def _validate_quality_tier(cls, value: QualityTier) -> QualityTier:  # noqa: D401
        """Ensure the quality tier matches one of the supported values."""

        tiers: set[QualityTier] = {"conservative", "balanced", "aggressive"}
        if value not in tiers:
            raise ValueError(f"Unsupported quality tier: {value}")
        return value


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""

    return Settings()


__all__ = ["Settings", "get_settings", "QualityTier"]
