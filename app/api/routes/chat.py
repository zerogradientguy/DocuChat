"""Chat API routes."""
from fastapi import APIRouter, HTTPException, Depends
from app.models.schemas import ChatRequest, ChatResponse, ErrorResponse
from app.services.rag_service import RAGService

router = APIRouter(prefix="/api", tags=["chat"])


def get_rag_service():
    """Dependency for RAG service."""
    return RAGService()


@router.post(
    "/chat",
    response_model=ChatResponse,
    responses={400: {"model": ErrorResponse}}
)
async def chat(
    request: ChatRequest,
    service: RAGService = Depends(get_rag_service)
):
    """
    Send a message to the chatbot and get a response.

    - **message**: User's question or message
    - **document_id**: Optional - filter response to specific document

    Returns the chatbot's response with source references.
    """
    try:
        response, sources = service.query(
            question=request.message,
            document_id=request.document_id
        )

        return ChatResponse(
            response=response,
            sources=sources
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating response: {str(e)}"
        )
