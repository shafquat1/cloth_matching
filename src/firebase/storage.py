import io
import base64
from PIL import Image

MAX_SIZE = (400, 400)
JPEG_QUALITY = 72


def process_image(file_bytes: bytes) -> str:
    """
    Resize and compress image bytes, then return a base64 data URL.
    Images are capped at 400x400 px and saved as JPEG at quality 72
    so the resulting base64 string stays well under Firestore's 1MB doc limit.
    """
    img = Image.open(io.BytesIO(file_bytes))
    img.thumbnail(MAX_SIZE, Image.LANCZOS)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=JPEG_QUALITY, optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/jpeg;base64,{b64}"
