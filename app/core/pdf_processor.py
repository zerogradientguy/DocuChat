"""PDF text extraction and processing."""
import re
from typing import List, Tuple
from PyPDF2 import PdfReader
from io import BytesIO


class PDFProcessor:
    """Handles PDF text extraction and chunking."""

    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def extract_text(self, pdf_content: bytes) -> Tuple[str, int]:
        """
        Extract text from PDF bytes.

        Args:
            pdf_content: PDF file content as bytes

        Returns:
            Tuple of (extracted text, page count)
        """
        pdf_file = BytesIO(pdf_content)
        reader = PdfReader(pdf_file)

        text_parts = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

        full_text = "\n\n".join(text_parts)
        return self._clean_text(full_text), len(reader.pages)

    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text."""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters that might cause issues
        text = re.sub(r'[^\w\s.,;:!?()\'"-]', '', text)
        return text.strip()

    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.

        Args:
            text: Full document text

        Returns:
            List of text chunks
        """
        if not text:
            return []

        words = text.split()
        chunks = []

        start = 0
        while start < len(words):
            end = start + self.chunk_size
            chunk_words = words[start:end]
            chunk = ' '.join(chunk_words)

            if chunk:
                chunks.append(chunk)

            # Move start position with overlap
            start = end - self.chunk_overlap

            # Prevent infinite loop for small texts
            if start >= len(words) - self.chunk_overlap:
                break

        return chunks

    def process_pdf(self, pdf_content: bytes) -> Tuple[List[str], int]:
        """
        Complete PDF processing pipeline.

        Args:
            pdf_content: PDF file content as bytes

        Returns:
            Tuple of (list of chunks, page count)
        """
        text, page_count = self.extract_text(pdf_content)
        chunks = self.chunk_text(text)
        return chunks, page_count
