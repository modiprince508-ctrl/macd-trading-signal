"""Server-side validation for uploaded stock symbol CSV/TXT files."""

from pathlib import Path

ALLOWED_UPLOAD_EXTENSIONS = frozenset({".csv", ".txt"})
MAX_UPLOAD_BYTES = 1024 * 1024  # 1 MiB

_BINARY_MAGIC_PREFIXES = (
    b"II*\x00",       # TIFF (little-endian)
    b"MM\x00*",       # TIFF (big-endian)
    b"II+\x00",       # BigTIFF (little-endian)
    b"MM\x00+",       # BigTIFF (big-endian)
    b"\x89PNG\r\n\x1a\n",  # PNG
    b"\xff\xd8\xff",  # JPEG
    b"GIF87a",        # GIF
    b"GIF89a",        # GIF
    b"BM",            # BMP
    b"%PDF-",         # PDF
    b"PK\x03\x04",    # ZIP / XLSX / DOCX
)


class UploadValidationError(ValueError):
    """Raised when an uploaded file fails extension, size, or content checks."""


def validate_and_decode_stock_upload(filename: str, raw_bytes: bytes) -> str:
    """Validate uploaded filename and bytes, returning decoded UTF-8 text.

    Rejects unsupported extensions, oversized payloads, binary/image magic headers
    (including TIFF/PNG/JPEG disguised as .csv/.txt), NUL bytes, and invalid UTF-8.
    """
    if not filename:
        raise UploadValidationError("Uploaded file must have a valid filename.")

    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_UPLOAD_EXTENSIONS:
        raise UploadValidationError(
            f"Unsupported file extension '{ext or '(none)'}'. Only .csv and .txt files are allowed."
        )

    if not isinstance(raw_bytes, (bytes, bytearray)):
        raise UploadValidationError("Uploaded payload must be bytes.")

    data = bytes(raw_bytes)
    if len(data) == 0:
        raise UploadValidationError("Uploaded file is empty.")

    if len(data) > MAX_UPLOAD_BYTES:
        raise UploadValidationError(
            f"Uploaded file exceeds the {MAX_UPLOAD_BYTES // 1024} KB limit."
        )

    if any(data.startswith(prefix) for prefix in _BINARY_MAGIC_PREFIXES):
        raise UploadValidationError(
            "Binary or image file content detected. Upload plain UTF-8 CSV or TXT text only."
        )

    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        raise UploadValidationError(
            "WebP image content detected. Upload plain UTF-8 CSV or TXT text only."
        )

    if b"\x00" in data:
        raise UploadValidationError(
            "Binary NUL bytes detected. Upload plain UTF-8 CSV or TXT text only."
        )

    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise UploadValidationError(
            "Uploaded file is not valid UTF-8 text."
        ) from exc
