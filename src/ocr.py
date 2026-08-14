"""
OCR Module for Janta Darbar AI.
Extracts Hindi and English text from grievance images (JPG, JPEG, PNG) and PDFs on CPU.
Uses EasyOCR with PyTesseract / PIL fallback support.
"""

import io
import logging
from pathlib import Path
from typing import Dict, Any, Union, Optional
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np

import config

logger = logging.getLogger("janta_darbar.ocr")


class OCREngine:
    """
    CPU-compatible OCR engine supporting Hindi ('hi') and English ('en').
    """
    _instance: Optional['OCREngine'] = None

    def __init__(self, languages=config.OCR_LANGUAGES):
        self.languages = languages
        self.reader = None
        self.engine_name = "None"
        self._init_ocr()

    @classmethod
    def get_instance(cls) -> 'OCREngine':
        """Singleton pattern for OCR reader to avoid repeated model loading in memory."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _init_ocr(self):
        """Initialize EasyOCR reader on CPU or fallback."""
        try:
            import easyocr
            logger.info(f"Initializing EasyOCR with languages {self.languages} on CPU...")
            # gpu=False ensures purely CPU execution
            self.reader = easyocr.Reader(self.languages, gpu=False, verbose=False)
            self.engine_name = f"EasyOCR (CPU: {','.join(self.languages)})"
            logger.info("EasyOCR initialized successfully.")
        except Exception as e:
            logger.warning(f"EasyOCR initialization failed ({str(e)}). Checking PyTesseract fallback...")
            try:
                import pytesseract
                # Test pytesseract call
                pytesseract.get_tesseract_version()
                self.engine_name = "PyTesseract (System Binary)"
                logger.info("PyTesseract initialized successfully.")
            except Exception as pe:
                logger.warning(f"PyTesseract also unavailable ({str(pe)}).")
                self.engine_name = "DEMO FALLBACK OCR (PIL Direct Analysis)"

    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """Apply enhancement to improve OCR recognition on scanned / low-contrast applications."""
        if not config.ENABLE_IMAGE_ENHANCEMENT:
            return image

        try:
            # Convert to RGB if needed
            if image.mode != "RGB":
                image = image.convert("RGB")

            # Slight sharpness and contrast enhancement
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.4)

            sharpness = ImageEnhance.Sharpness(image)
            image = sharpness.enhance(1.2)

            return image
        except Exception as e:
            logger.debug(f"Image preprocessing skipped: {e}")
            return image

    def extract_text(self, file_input: Union[str, Path, bytes, Image.Image]) -> Dict[str, Any]:
        """
        Extract text from file path, byte stream, or PIL Image.
        
        Returns:
        {
            "success": bool,
            "extracted_text": str,
            "confidence_avg": float,
            "engine": str,
            "error": Optional[str]
        }
        """
        try:
            # 1. Load image
            pil_img: Optional[Image.Image] = None

            if isinstance(file_input, (str, Path)):
                path = Path(file_input)
                if not path.exists():
                    return {
                        "success": False,
                        "extracted_text": "",
                        "confidence_avg": 0.0,
                        "engine": self.engine_name,
                        "error": f"File not found: {path}"
                    }

                # Handle PDF
                if path.suffix.lower() == ".pdf":
                    return self._extract_from_pdf(path)

                pil_img = Image.open(path)

            elif isinstance(file_input, bytes):
                # Check for PDF header (%PDF)
                if file_input.startswith(b"%PDF"):
                    return self._extract_from_pdf_bytes(file_input)
                pil_img = Image.open(io.BytesIO(file_input))

            elif isinstance(file_input, Image.Image):
                pil_img = file_input
            else:
                return {
                    "success": False,
                    "extracted_text": "",
                    "confidence_avg": 0.0,
                    "engine": self.engine_name,
                    "error": "Unsupported input format provided to OCR"
                }

            if pil_img is None:
                return {
                    "success": False,
                    "extracted_text": "",
                    "confidence_avg": 0.0,
                    "engine": self.engine_name,
                    "error": "Failed to decode image data"
                }

            # 2. Preprocess image
            processed_img = self._preprocess_image(pil_img)
            img_np = np.array(processed_img)

            # 3. Perform OCR
            if self.reader is not None:
                # EasyOCR execution
                results = self.reader.readtext(img_np)
                # results is list of (bbox, text, prob)
                extracted_lines = []
                confidences = []

                for item in results:
                    if len(item) >= 3:
                        _, text, conf = item
                        if text and text.strip():
                            extracted_lines.append(text.strip())
                            confidences.append(float(conf))

                full_text = "\n".join(extracted_lines)
                avg_conf = round(float(np.mean(confidences)), 2) if confidences else 0.0

                return {
                    "success": True,
                    "extracted_text": full_text,
                    "confidence_avg": avg_conf,
                    "engine": self.engine_name,
                    "error": None
                }

            # Fallback to pytesseract if available
            try:
                import pytesseract
                full_text = pytesseract.image_to_string(processed_img, lang="hin+eng")
                return {
                    "success": True,
                    "extracted_text": full_text.strip(),
                    "confidence_avg": 0.75,
                    "engine": "PyTesseract (hin+eng)",
                    "error": None
                }
            except Exception:
                pass

            return {
                "success": False,
                "extracted_text": "",
                "confidence_avg": 0.0,
                "engine": self.engine_name,
                "error": "No OCR engine available on system. Please verify EasyOCR installation."
            }

        except Exception as e:
            logger.error(f"OCR execution error: {str(e)}", exc_info=True)
            return {
                "success": False,
                "extracted_text": "",
                "confidence_avg": 0.0,
                "engine": self.engine_name,
                "error": f"OCR processing failed: {str(e)}"
            }

    def _extract_from_pdf(self, path: Path) -> Dict[str, Any]:
        """Extract text from PDF file."""
        try:
            # Try pypdf or PyPDF2 if installed
            try:
                import pypdf
                reader = pypdf.PdfReader(str(path))
                text = "".join([page.extract_text() or "" for page in reader.pages])
                if text.strip():
                    return {
                        "success": True,
                        "extracted_text": text.strip(),
                        "confidence_avg": 0.95,
                        "engine": "pypdf Direct Extractor",
                        "error": None
                    }
            except ImportError:
                pass

            return {
                "success": False,
                "extracted_text": "",
                "confidence_avg": 0.0,
                "engine": "PDF Processor",
                "error": "PDF text extraction requires pypdf or image-converted PDF rendering."
            }
        except Exception as e:
            return {
                "success": False,
                "extracted_text": "",
                "confidence_avg": 0.0,
                "engine": "PDF Processor",
                "error": f"Failed to process PDF: {str(e)}"
            }

    def _extract_from_pdf_bytes(self, data: bytes) -> Dict[str, Any]:
        """Extract text from PDF byte stream."""
        try:
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(data))
            text = "".join([page.extract_text() or "" for page in reader.pages])
            if text.strip():
                return {
                    "success": True,
                    "extracted_text": text.strip(),
                    "confidence_avg": 0.95,
                    "engine": "pypdf Direct Extractor",
                    "error": None
                }
            return {
                "success": False,
                "extracted_text": "",
                "confidence_avg": 0.0,
                "engine": "pypdf Direct Extractor",
                "error": "No digital text found in uploaded PDF (scanned PDF requires image rendering)."
            }
        except Exception as e:
            return {
                "success": False,
                "extracted_text": "",
                "confidence_avg": 0.0,
                "engine": "PDF Processor",
                "error": f"Failed to process PDF: {str(e)}"
            }


# Top-level functional interface
def extract_text(file_input: Union[str, Path, bytes, Image.Image]) -> Dict[str, Any]:
    """Extract text from an application image or PDF."""
    engine = OCREngine.get_instance()
    return engine.extract_text(file_input)
