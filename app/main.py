"""DocuChat - PDF-based Conversational AI Assistant.

Main FastAPI application entry point.
"""
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.config import get_settings
from app.api.routes import upload_router, chat_router, documents_router
from app.models.schemas import HealthResponse

# Initialize FastAPI application
app = FastAPI(
    title="DocuChat",
    description="PDF-based Conversational AI Assistant - Upload documents and chat with AI about their content",
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(documents_router)

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "..", "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/", include_in_schema=False)
async def root():
    """Serve the main application page."""
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "DocuChat API is running. Visit /docs for API documentation."}


@app.get("/health", response_model=HealthResponse, tags=["health"])
async def health_check():
    """Health check endpoint for monitoring."""
    return HealthResponse(
        status="healthy",
        version=__version__
    )


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    settings = get_settings()

    # Ensure required directories exist
    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs(settings.vector_store_path, exist_ok=True)

    print(f"DocuChat v{__version__} started successfully")
    if not settings.openrouter_api_key:
        print("Warning: OPENROUTER_API_KEY not configured. Using fallback mode.")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
