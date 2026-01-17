"""
PDF Extraction Module
Handles text extraction from PDFs (text-based and scanned)
"""

import pdfplumber
from PIL import Image
import pytesseract
import io
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extract text from PDF files, with OCR fallback for scanned documents"""

    def __init__(self, tesseract_path: str = None):
        """
        Initialize PDF extractor
        
        Args:
            tesseract_path: Path to tesseract executable (optional)
        """
        if tesseract_path:
            pytesseract.pytesseract.pytesseract_cmd = tesseract_path
        self.min_text_threshold = 0.1  # 10% of document must be text

    def extract_text(self, pdf_path: str) -> str:
        """
        Extract text from PDF with automatic OCR detection
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text
            
        Raises:
            ValueError: If PDF is invalid or extraction fails
        """
        pdf_path = Path(pdf_path)
        
        if not pdf_path.exists():
            raise ValueError(f"PDF file not found: {pdf_path}")

        try:
            # Try text-based extraction first
            text = self._extract_text_pdfplumber(pdf_path)
            
            # If insufficient text, use OCR
            if self._is_scanned_pdf(text):
                logger.info(f"PDF appears scanned, using OCR for {pdf_path.name}")
                text = self._extract_text_ocr(pdf_path)
            
            return text.strip()
            
        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {e}")
            raise ValueError(f"Failed to extract text from PDF: {str(e)}")

    def _extract_text_pdfplumber(self, pdf_path: Path) -> str:
        """Extract text using pdfplumber (for text-based PDFs)"""
        text = ""
        
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        return text

    def _extract_text_ocr(self, pdf_path: Path) -> str:
        """Extract text using OCR (for scanned PDFs)"""
        text = ""
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    # Convert PDF page to image
                    pil_image = page.to_image().original
                    
                    # Apply OCR
                    page_text = pytesseract.image_to_string(pil_image)
                    text += page_text + "\n"
                    
                    logger.debug(f"OCR completed for page {page_num}")
        
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            raise
        
        return text

    def _is_scanned_pdf(self, text: str) -> bool:
        """
        Determine if PDF is scanned based on text extraction ratio
        
        Args:
            text: Extracted text
            
        Returns:
            True if PDF appears to be scanned
        """
        # If less than 10% of expected content extracted, likely scanned
        return len(text.strip()) < 500  # Heuristic: less than 500 chars = likely scanned

    def validate_pdf(self, pdf_path: str) -> bool:
        """
        Validate if file is a valid PDF
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            True if valid PDF
        """
        try:
            pdf_path = Path(pdf_path)
            if not pdf_path.suffix.lower() == '.pdf':
                return False
            
            with pdfplumber.open(pdf_path) as pdf:
                return len(pdf.pages) > 0
                
        except Exception:
            return False
