"""Document management service."""
import os
import uuid
from datetime import datetime
from typing import Optional, List, Dict
import aiofiles

from app.config import get_settings
from app.core.pdf_processor import PDFProcessor
from app.core.embeddings import EmbeddingService
from app.core.vector_store import VectorStore


class DocumentService:
    """Handles document upload, storage, and management."""

    def __init__(self):
        self.settings = get_settings()
        self.pdf_processor = PDFProcessor(
            chunk_size=self.settings.chunk_size,
            chunk_overlap=self.settings.chunk_overlap
        )
        self.embedding_service = EmbeddingService(self.settings.embedding_model)
        self.vector_store = VectorStore(
            dimension=self.embedding_service.embedding_dimension,
            store_path=self.settings.vector_store_path
        )

        # Ensure upload directory exists
        os.makedirs(self.settings.upload_dir, exist_ok=True)

    async def upload_document(self, filename: str, content: bytes) -> Dict:
        """
        Process and store an uploaded PDF document.

        Args:
            filename: Original filename
            content: PDF file content

        Returns:
            Document metadata dictionary
        """
        # Generate unique document ID
        doc_id = str(uuid.uuid4())

        # Process PDF
        chunks, page_count = self.pdf_processor.process_pdf(content)

        if not chunks:
            raise ValueError("Could not extract text from the PDF document")

        # Generate embeddings for chunks
        embeddings = self.embedding_service.embed_texts(chunks)

        # Store in vector store
        metadata = {
            'filename': filename,
            'uploaded_at': datetime.utcnow().isoformat(),
            'pages': page_count,
            'chunks': len(chunks)
        }

        self.vector_store.add_document(doc_id, chunks, embeddings, metadata)

        # Optionally save the original PDF
        pdf_path = os.path.join(self.settings.upload_dir, f"{doc_id}.pdf")
        async with aiofiles.open(pdf_path, 'wb') as f:
            await f.write(content)

        return {
            'document_id': doc_id,
            'filename': filename,
            'pages': page_count,
            'chunks': len(chunks)
        }

    def list_documents(self) -> List[Dict]:
        """Get all uploaded documents."""
        return self.vector_store.list_documents()

    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get document by ID."""
        return self.vector_store.get_document(doc_id)

    def delete_document(self, doc_id: str) -> bool:
        """Delete a document."""
        # Delete from vector store
        deleted = self.vector_store.delete_document(doc_id)

        if deleted:
            # Delete the PDF file if exists
            pdf_path = os.path.join(self.settings.upload_dir, f"{doc_id}.pdf")
            if os.path.exists(pdf_path):
                os.remove(pdf_path)

        return deleted
