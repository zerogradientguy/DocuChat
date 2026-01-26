"""Tests for document upload functionality."""
import pytest
from fastapi.testclient import TestClient
from io import BytesIO
from app.main import app


client = TestClient(app)


class TestUploadEndpoint:
    """Test cases for /api/upload endpoint."""

    def test_upload_valid_pdf(self):
        """Test uploading a valid PDF file."""
        # Create a minimal valid PDF
        pdf_content = b"""%PDF-1.4
1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj
2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj
3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R >> endobj
4 0 obj << /Length 44 >> stream
BT /F1 12 Tf 100 700 Td (Test Document) Tj ET
endstream endobj
xref
0 5
0000000000 65535 f
0000000009 00000 n
0000000058 00000 n
0000000115 00000 n
0000000214 00000 n
trailer << /Size 5 /Root 1 0 R >>
startxref
306
%%EOF"""

        files = {"file": ("test.pdf", BytesIO(pdf_content), "application/pdf")}
        response = client.post("/api/upload", files=files)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "document_id" in data

    def test_upload_non_pdf(self):
        """Test uploading a non-PDF file."""
        files = {"file": ("test.txt", BytesIO(b"Hello World"), "text/plain")}
        response = client.post("/api/upload", files=files)

        assert response.status_code == 400

    def test_upload_empty_file(self):
        """Test uploading an empty file."""
        files = {"file": ("empty.pdf", BytesIO(b""), "application/pdf")}
        response = client.post("/api/upload", files=files)

        assert response.status_code == 400


class TestHealthEndpoint:
    """Test cases for /health endpoint."""

    def test_health_check(self):
        """Test health check returns healthy status."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
