"""Document upload API routes."""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from app.models.schemas import UploadResponse, ErrorResponse
from app.services.document_service import DocumentService
from app.config import get_settings

router = APIRouter(prefix="/api", tags=["upload"])


def get_document_service():
    """Dependency for document service."""
    return DocumentService()


@router.post(
    "/upload",
    response_model=UploadResponse,
    responses={400: {"model": ErrorResponse}, 413: {"model": ErrorResponse}}
)
async def upload_document(
    file: UploadFile = File(...),
    service: DocumentService = Depends(get_document_service)
):
    """
    Upload a PDF document for the chatbot knowledge base.

    - **file**: PDF file to upload (max 10MB)

    Returns document metadata including ID, filename, pages, and chunks.
    """
    settings = get_settings()

    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are accepted"
        )

    # Read file content
    content = await file.read()

    # Validate file size
    if len(content) > settings.max_file_size:
        raise HTTPException(
            status_code=413,
            detail=f"File size exceeds maximum limit of {settings.max_file_size // (1024*1024)}MB"
        )

    try:
        result = await service.upload_document(file.filename, content)

        return UploadResponse(
            success=True,
            message="Document uploaded and processed successfully",
            document_id=result['document_id'],
            filename=result['filename'],
            pages=result['pages'],
            chunks=result['chunks']
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing document: {str(e)}"
        )
