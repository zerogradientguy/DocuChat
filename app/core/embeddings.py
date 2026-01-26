"""Text embedding generation service."""
from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingService:
    """Handles text embedding generation using sentence-transformers."""

    _instance = None
    _model = None

    def __new__(cls, model_name: str = "all-MiniLM-L6-v2"):
        """Singleton pattern to avoid loading model multiple times."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        if self._model is None:
            self.model_name = model_name
            self._load_model()

    def _load_model(self):
        """Lazy load the embedding model."""
        self._model = SentenceTransformer(self.model_name)

    def embed_text(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text.

        Args:
            text: Input text

        Returns:
            Embedding vector as numpy array
        """
        embedding = self._model.encode(text, convert_to_numpy=True)
        return embedding

    def embed_texts(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for multiple texts.

        Args:
            texts: List of input texts

        Returns:
            Array of embedding vectors
        """
        embeddings = self._model.encode(texts, convert_to_numpy=True)
        return embeddings

    @property
    def embedding_dimension(self) -> int:
        """Get the dimension of embeddings."""
        return self._model.get_sentence_embedding_dimension()
