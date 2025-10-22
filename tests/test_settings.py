from pdf_ocr.settings import Settings


def test_settings_defaults():
    settings = Settings()
    assert settings.quality_tier == "conservative"
    assert settings.max_upload_mb == 200
    assert settings.enabled_result_formats == {"text", "markdown", "json"}
