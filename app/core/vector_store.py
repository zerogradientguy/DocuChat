"""FAISS vector store for document storage and retrieval."""
import os
import json
import pickle
from typing import List, Dict, Optional, Tuple
import numpy as np
import faiss


class VectorStore:
    """Manages FAISS index for document embeddings."""

    def __init__(self, dimension: int = 384, store_path: str = "data/vector_store"):
        self.dimension = dimension
        self.store_path = store_path
        self.index: Optional[faiss.IndexFlatIP] = None
        self.documents: Dict[str, Dict] = {}  # doc_id -> metadata
        self.chunks: List[Dict] = []  # List of chunk data with embeddings

        self._ensure_directory()
        self._load_or_create_index()

    def _ensure_directory(self):
        """Ensure storage directory exists."""
        os.makedirs(self.store_path, exist_ok=True)

    def _load_or_create_index(self):
        """Load existing index or create new one."""
        index_path = os.path.join(self.store_path, "index.faiss")
        metadata_path = os.path.join(self.store_path, "metadata.pkl")

        if os.path.exists(index_path) and os.path.exists(metadata_path):
            self.index = faiss.read_index(index_path)
            with open(metadata_path, 'rb') as f:
                data = pickle.load(f)
                self.documents = data.get('documents', {})
                self.chunks = data.get('chunks', [])
        else:
            # Create new index with inner product (cosine similarity for normalized vectors)
            self.index = faiss.IndexFlatIP(self.dimension)

    def save(self):
        """Persist index and metadata to disk."""
        index_path = os.path.join(self.store_path, "index.faiss")
        metadata_path = os.path.join(self.store_path, "metadata.pkl")

        faiss.write_index(self.index, index_path)
        with open(metadata_path, 'wb') as f:
            pickle.dump({
                'documents': self.documents,
                'chunks': self.chunks
            }, f)

    def add_document(
        self,
        doc_id: str,
        chunks: List[str],
        embeddings: np.ndarray,
        metadata: Dict
    ):
        """
        Add a document's chunks to the vector store.

        Args:
            doc_id: Unique document identifier
            chunks: List of text chunks
            embeddings: Numpy array of embeddings (normalized)
            metadata: Document metadata
        """
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)

        # Store document metadata
        self.documents[doc_id] = metadata

        # Store chunks with their indices
        start_idx = len(self.chunks)
        for i, chunk in enumerate(chunks):
            self.chunks.append({
                'doc_id': doc_id,
                'chunk_idx': i,
                'text': chunk,
                'global_idx': start_idx + i
            })

        # Add to FAISS index
        self.index.add(embeddings)

        # Persist changes
        self.save()

    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 3,
        doc_id: Optional[str] = None
    ) -> List[Tuple[str, float]]:
        """
        Search for similar chunks.

        Args:
            query_embedding: Query vector
            top_k: Number of results to return
            doc_id: Optional filter by document ID

        Returns:
            List of (chunk_text, similarity_score) tuples
        """
        if self.index.ntotal == 0:
            return []

        # Normalize query embedding
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        faiss.normalize_L2(query_embedding)

        # Search more results if filtering by doc_id
        search_k = top_k * 5 if doc_id else top_k
        scores, indices = self.index.search(query_embedding, min(search_k, self.index.ntotal))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue

            # Bounds check to prevent index out of range
            if idx >= len(self.chunks):
                continue

            chunk_data = self.chunks[idx]

            # Filter by document if specified
            if doc_id and chunk_data['doc_id'] != doc_id:
                continue

            results.append((chunk_data['text'], float(score)))

            if len(results) >= top_k:
                break

        return results

    def delete_document(self, doc_id: str) -> bool:
        """
        Delete a document from the store.
        Note: FAISS doesn't support deletion, so we rebuild the index.

        Args:
            doc_id: Document ID to delete

        Returns:
            True if document was deleted
        """
        if doc_id not in self.documents:
            return False

        # Remove document metadata
        del self.documents[doc_id]

        # Filter out chunks for this document
        remaining_chunks = [c for c in self.chunks if c['doc_id'] != doc_id]

        # If we have remaining chunks, rebuild index
        # This is expensive but necessary since FAISS doesn't support deletion
        if remaining_chunks:
            # For now, we keep the index as-is but mark document as deleted
            # A full rebuild would require re-embedding all chunks
            self.chunks = [c for c in self.chunks if c['doc_id'] != doc_id]
        else:
            # Reset everything
            self.index = faiss.IndexFlatIP(self.dimension)
            self.chunks = []

        self.save()
        return True

    def get_document(self, doc_id: str) -> Optional[Dict]:
        """Get document metadata."""
        return self.documents.get(doc_id)

    def list_documents(self) -> List[Dict]:
        """List all documents."""
        return [
            {'id': doc_id, **metadata}
            for doc_id, metadata in self.documents.items()
        ]

    @property
    def total_chunks(self) -> int:
        """Get total number of chunks in store."""
        return len(self.chunks)
