"""API tests: run the real pipeline on the bundled sample images."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from main import UPLOAD_DIR, app

SAMPLES = Path(__file__).resolve().parent.parent / "samples"
client = TestClient(app)


def _post(endpoint, name):
    path = SAMPLES / name
    mime = "image/png" if name.endswith(".png") else "image/jpeg"
    with open(path, "rb") as handle:
        return client.post(endpoint, files={"image": (name, handle, mime)})


@pytest.mark.parametrize("name", ["image.jpeg", "sample.png"])
def test_analyze_returns_a_scored_result(name):
    response = _post("/analyze", name)
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"trust_score", "risk_level", "reasons", "indicators"}
    assert 0 <= body["trust_score"] <= 100
    assert body["risk_level"] in {"Safe", "Uncertain", "Suspicious"}
    assert isinstance(body["reasons"], list)


def test_risk_level_matches_the_score():
    body = _post("/analyze", "sample.png").json()
    score = body["trust_score"]
    expected = "Safe" if score >= 80 else "Uncertain" if score >= 50 else "Suspicious"
    assert body["risk_level"] == expected


def test_a_png_saved_with_a_jpeg_name_is_flagged():
    # samples/image.jpeg is really a PNG, so the format check must catch it.
    body = _post("/analyze", "image.jpeg").json()
    assert "Format mismatch" in body["reasons"]


def test_download_report_returns_a_pdf():
    response = _post("/download-report", "sample.png")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")


def test_uploads_are_deleted_after_analysis():
    _post("/analyze", "sample.png")
    leftovers = list(Path(UPLOAD_DIR).glob("*")) if Path(UPLOAD_DIR).exists() else []
    assert leftovers == []
