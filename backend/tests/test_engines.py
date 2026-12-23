"""Engine tests on small synthetic images, so they do not depend on any sample photo."""

import numpy as np
import pytest
from PIL import Image

from engines.digital_forensics.ela_detector import analyze_ela
from engines.digital_forensics.noise_detector import analyze_noise
from engines.digital_forensics.validation_detector import validate_image
from engines.visual_analysis.background_detector import analyze_background
from engines.visual_analysis.lighting_detector import analyze_lighting
from engines.visual_analysis.texture_detector import analyze_texture
from services.results_formatter import format_results


@pytest.fixture
def flat_image(tmp_path):
    path = tmp_path / "flat.png"
    Image.new("RGB", (400, 400), (128, 128, 128)).save(path)
    return str(path)


@pytest.fixture
def noisy_image(tmp_path):
    rng = np.random.default_rng(7)
    pixels = rng.integers(0, 256, (400, 400, 3), dtype=np.uint8)
    path = tmp_path / "noisy.png"
    Image.fromarray(pixels).save(path)
    return str(path)


def test_jpg_extension_matches_jpeg_content(tmp_path):
    path = tmp_path / "photo.jpg"
    Image.new("RGB", (400, 400), (10, 120, 200)).save(path, "JPEG")
    assert validate_image(str(path))["format_match"] is True


def test_png_with_a_jpg_name_is_a_mismatch(tmp_path):
    path = tmp_path / "fake.jpg"
    Image.new("RGB", (400, 400), (10, 120, 200)).save(path, "PNG")
    result = validate_image(str(path))
    assert result["format_match"] is False
    assert "File extension does not match actual image format" in result["indicators"]


def test_noise_score_separates_flat_from_noisy(flat_image, noisy_image):
    assert analyze_noise(flat_image)["noise_score"] < 1
    assert analyze_noise(noisy_image)["noise_score"] > 30


def test_flat_image_is_flagged_as_smooth(flat_image):
    assert analyze_texture(flat_image)["texture_score"] > 0
    assert analyze_background(flat_image)["background_score"] > 0
    assert analyze_lighting(flat_image)["lighting_score"] > 0


def test_ela_score_is_a_non_negative_number(noisy_image):
    assert analyze_ela(noisy_image)["ela_score"] >= 0


def test_ela_accepts_png_with_transparency_and_leaves_no_files(tmp_path, monkeypatch):
    path = tmp_path / "alpha.png"
    Image.new("RGBA", (64, 64), (200, 30, 30, 128)).save(path)
    monkeypatch.chdir(tmp_path)

    assert analyze_ela(str(path))["ela_score"] >= 0
    assert not (tmp_path / "temp_ela.jpg").exists()


def _blank_data(**overrides):
    data = {
        "validation": {"format_match": True, "indicators": []},
        "ela": {"ela_score": 0},
        "lighting": {"lighting_score": 0, "indicators": []},
        "clone": {"clone_score": 0},
        "texture": {"texture_score": 0, "indicators": []},
        "background": {"background_score": 0, "indicators": []},
        "anatomy": {"anatomy_score": 0, "indicators": []},
    }
    data.update(overrides)
    return data


def test_a_clean_result_scores_100_and_is_safe():
    result = format_results(_blank_data())
    assert result["trust_score"] == 100
    assert result["risk_level"] == "Safe"


def test_every_flag_together_cannot_go_below_zero():
    result = format_results(
        _blank_data(
            validation={"format_match": False, "indicators": []},
            ela={"ela_score": 99},
            lighting={"lighting_score": 20, "indicators": []},
            clone={"clone_score": 30},
            texture={"texture_score": 20, "indicators": []},
            background={"background_score": 20, "indicators": []},
            anatomy={"anatomy_score": 20, "indicators": []},
        )
    )
    assert result["trust_score"] == 0
    assert result["risk_level"] == "Suspicious"
