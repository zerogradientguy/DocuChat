"""RAG (Retrieval-Augmented Generation) service."""
from typing import Optional, List, Tuple

from app.config import get_settings
from app.core.embeddings import EmbeddingService
from app.core.vector_store import VectorStore
from app.core.llm import LLMService


class RAGService:
    """Orchestrates the RAG pipeline for question answering."""

    def __init__(self):
        self.settings = get_settings()
        self.embedding_service = EmbeddingService(self.settings.embedding_model)
        self.vector_store = VectorStore(
            dimension=self.embedding_service.embedding_dimension,
            store_path=self.settings.vector_store_path
        )
        self.llm_service = LLMService(
            api_key=self.settings.openrouter_api_key,
            model=self.settings.llm_model,
            base_url=self.settings.openrouter_base_url,
            app_name=self.settings.app_name,
            app_url=self.settings.app_url
        )

    def query(
        self,
        question: str,
        document_id: Optional[str] = None
    ) -> Tuple[str, List[str]]:
        """
        Process a user question and generate a response.

        Args:
            question: User's question
            document_id: Optional filter to specific document

        Returns:
            Tuple of (response text, list of source excerpts)
        """
        # Check if we have any documents
        if self.vector_store.total_chunks == 0:
            return (
                "No documents have been uploaded yet. Please upload a PDF document first to start asking questions.",
                []
            )

        # Generate embedding for the question
        query_embedding = self.embedding_service.embed_text(question)

        # Retrieve relevant chunks
        relevant_chunks = self.vector_store.search(
            query_embedding,
            top_k=self.settings.top_k_results,
            doc_id=document_id
        )

        if not relevant_chunks:
            return (
                "I couldn't find relevant information in the uploaded documents for your question. "
                "Please try rephrasing your question or upload a document that contains the information you're looking for.",
                []
            )

        # Generate response using LLM
        response = self.llm_service.generate_response(question, relevant_chunks)

        # Extract source texts for citation
        sources = [chunk[:200] + "..." if len(chunk) > 200 else chunk
                   for chunk, _ in relevant_chunks]

        return response, sources

    def has_documents(self) -> bool:
        """Check if any documents have been uploaded."""
        return self.vector_store.total_chunks > 0
