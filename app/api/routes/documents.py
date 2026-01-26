"""Document management API routes."""
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from app.models.schemas import DocumentListResponse, DocumentInfo, ErrorResponse
from app.services.document_service import DocumentService

router = APIRouter(prefix="/api", tags=["documents"])


def get_document_service():
    """Dependency for document service."""
    return DocumentService()


@router.get(
    "/documents",
    response_model=DocumentListResponse
)
async def list_documents(
    service: DocumentService = Depends(get_document_service)
):
    """
    Get list of all uploaded documents.

    Returns list of documents with metadata.
    """
    docs = service.list_documents()

    return DocumentListResponse(
        documents=[
            DocumentInfo(
                id=doc['id'],
                filename=doc['filename'],
                uploaded_at=datetime.fromisoformat(doc['uploaded_at']),
                pages=doc['pages'],
                chunks=doc['chunks']
            )
            for doc in docs
        ]
    )


@router.delete(
    "/documents/{document_id}",
    responses={404: {"model": ErrorResponse}}
)
async def delete_document(
    document_id: str,
    service: DocumentService = Depends(get_document_service)
):
    """
    Delete a document from the knowledge base.

    - **document_id**: ID of the document to delete
    """
    deleted = service.delete_document(document_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {"success": True, "message": "Document deleted successfully"}
