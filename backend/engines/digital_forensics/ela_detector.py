import io

from PIL import Image, ImageChops


def analyze_ela(image_path):
    """Error level analysis.

    Re-saves the image as JPEG at quality 90 (in memory) and returns the largest
    per-channel difference between the original and the re-saved copy.
    """
    with Image.open(image_path) as source:
        original = source.convert("RGB")

    buffer = io.BytesIO()
    original.save(buffer, "JPEG", quality=90)
    buffer.seek(0)

    with Image.open(buffer) as resaved:
        compressed = resaved.convert("RGB")

    ela_image = ImageChops.difference(original, compressed)
    max_difference = max(high for _low, high in ela_image.getextrema())

    return {"ela_score": max_difference}
