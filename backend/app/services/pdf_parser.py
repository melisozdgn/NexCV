import io
import pdfplumber


class PDFParseError(Exception):
    """PDF okuma veya metin cikarma hatalari icin ozel istisna."""


def extract_text_from_pdf_bytes(file_bytes: bytes) -> str:
    """Bellekteki PDF byte verisinden metin cikarir."""
    if not file_bytes:
        raise PDFParseError("Yuklenen PDF dosyasi bos.")

    extracted_pages: list[str] = []

    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            if not pdf.pages:
                raise PDFParseError("PDF icinde sayfa bulunamadi.")

            for index, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                if text and text.strip():
                    extracted_pages.append(f"--- Sayfa {index} ---\n{text.strip()}")
    except PDFParseError:
        raise
    except Exception as exc:
        raise PDFParseError(f"PDF dosyasi okunamadi: {exc}") from exc

    full_text = "\n\n".join(extracted_pages).strip()
    if not full_text:
        raise PDFParseError(
            "PDF'ten metin cikarilamadi. Dosya taranmis bir gorsel olabilir; "
            "metin secilebilir bir PDF yukleyin."
        )

    return full_text
