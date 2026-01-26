"""Pydantic models for request/response validation."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    """Response model for document upload."""
    success: bool
    message: str
    document_id: str
    filename: str
    pages: int
    chunks: int


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str = Field(..., min_length=1, max_length=2000)
    document_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    response: str
    sources: List[str] = []


class DocumentInfo(BaseModel):
    """Document information model."""
    id: str
    filename: str
    uploaded_at: datetime
    pages: int
    chunks: int


class DocumentListResponse(BaseModel):
    """Response model for document list."""
    documents: List[DocumentInfo]


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
