import unittest

from upload_validation import (
    MAX_UPLOAD_BYTES,
    UploadValidationError,
    validate_and_decode_stock_upload,
)


class TestUploadValidation(unittest.TestCase):
    def test_valid_csv_and_txt_uploads(self):
        csv_text = validate_and_decode_stock_upload("stocks.csv", b"SYMBOL\nRELIANCE\nTCS\n")
        self.assertIn("RELIANCE", csv_text)

        txt_text = validate_and_decode_stock_upload("WATCHLIST.TXT", b"\xef\xbb\xbfINFY,HDFCBANK")
        self.assertEqual(txt_text, "INFY,HDFCBANK")

    def test_rejects_image_and_unsupported_extensions(self):
        for name in ("chart.tiff", "scan.tif", "photo.png", "pic.jpg", "doc.pdf", "noext"):
            with self.subTest(name=name):
                with self.assertRaises(UploadValidationError):
                    validate_and_decode_stock_upload(name, b"RELIANCE\n")

    def test_rejects_tiff_and_image_magic_bytes_disguised_as_csv_or_txt(self):
        payloads = {
            "tiff_le": b"II*\x00\x08\x00\x00\x00",
            "tiff_be": b"MM\x00*\x00\x00\x00\x08",
            "bigtiff": b"II+\x00\x08\x00\x00\x00",
            "png": b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR",
            "jpeg": b"\xff\xd8\xff\xe0\x00\x10JFIF",
            "webp": b"RIFF\x24\x00\x00\x00WEBPVP8 ",
        }
        for label, payload in payloads.items():
            for ext in (".csv", ".txt"):
                with self.subTest(label=label, ext=ext):
                    with self.assertRaises(UploadValidationError):
                        validate_and_decode_stock_upload(f"fake{ext}", payload)

    def test_rejects_nul_bytes_invalid_utf8_empty_and_oversized(self):
        with self.assertRaises(UploadValidationError):
            validate_and_decode_stock_upload("stocks.csv", b"RELIANCE\x00TCS")

        with self.assertRaises(UploadValidationError):
            validate_and_decode_stock_upload("stocks.txt", b"\xff\xfe\xfd\x80")

        with self.assertRaises(UploadValidationError):
            validate_and_decode_stock_upload("empty.csv", b"")

        with self.assertRaises(UploadValidationError):
            validate_and_decode_stock_upload("huge.csv", b"A" * (MAX_UPLOAD_BYTES + 1))


if __name__ == "__main__":
    unittest.main()
