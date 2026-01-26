"""Tests for chat functionality."""
import pytest
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


class TestChatEndpoint:
    """Test cases for /api/chat endpoint."""

    def test_chat_without_documents(self):
        """Test chat when no documents are uploaded."""
        response = client.post(
            "/api/chat",
            json={"message": "What is this about?"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        # Should indicate no documents uploaded

    def test_chat_empty_message(self):
        """Test chat with empty message."""
        response = client.post(
            "/api/chat",
            json={"message": ""}
        )

        assert response.status_code == 422  # Validation error

    def test_chat_long_message(self):
        """Test chat with very long message."""
        long_message = "a" * 3000  # Exceeds 2000 char limit
        response = client.post(
            "/api/chat",
            json={"message": long_message}
        )

        assert response.status_code == 422  # Validation error


class TestDocumentsEndpoint:
    """Test cases for /api/documents endpoint."""

    def test_list_documents_empty(self):
        """Test listing documents when none exist."""
        response = client.get("/api/documents")

        assert response.status_code == 200
        data = response.json()
        assert "documents" in data
        assert isinstance(data["documents"], list)

    def test_delete_nonexistent_document(self):
        """Test deleting a document that doesn't exist."""
        response = client.delete("/api/documents/nonexistent-id")

        assert response.status_code == 404
