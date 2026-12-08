from pathlib import Path
from io import BytesIO
import fitz
from PIL import Image
import pytesseract

def read_document(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        doc = fitz.open(stream=content, filetype="pdf")
        chunks = []
        for page in doc:
            text = page.get_text("text").strip()
            if text:
                chunks.append(text)
            else:
                # OCR scanned pages when Tesseract is installed.
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                image = Image.open(BytesIO(pix.tobytes("png")))
                try:
                    chunks.append(pytesseract.image_to_string(image))
                except Exception:
                    chunks.append("")
        return "\n".join(chunks).strip()
    if suffix in {".png", ".jpg", ".jpeg"}:
        image = Image.open(BytesIO(content))
        try:
            return pytesseract.image_to_string(image).strip()
        except Exception as exc:
            raise ValueError("Image OCR failed. Install Tesseract OCR and ensure it is on PATH.") from exc
    raise ValueError("Unsupported file type. Upload a PDF, JPG or PNG.")
