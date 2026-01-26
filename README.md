# DocuChat - PDF Chatbot Application

A Python-based chatbot application that enables users to upload PDF documents and interact with an AI assistant that answers questions based on the document content using RAG (Retrieval-Augmented Generation) techniques.

## Features

- **PDF Document Upload**: Upload and process PDF documents
- **AI-Powered Chat**: Ask questions and get contextual answers from your documents
- **RAG Architecture**: Uses embeddings and vector search for accurate retrieval
- **Modern UI**: Clean, professional chat interface
- **Docker Ready**: Containerized for easy deployment
- **AWS Optimized**: Configured for t3.micro free tier

## Technology Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI (Python 3.11) |
| PDF Processing | PyPDF2 |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Vector Store | FAISS |
| LLM | OpenRouter (Llama, Gemma, etc.) |
| Frontend | HTML5, CSS3, JavaScript |
| Containerization | Docker |

## Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose (for containerized deployment)
- OpenRouter API Key (free at https://openrouter.ai/keys)

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/docuchat.git
   cd docuchat
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenRouter API key
   ```

5. **Run the application**
   ```bash
   python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

6. **Open in browser**
   ```
   http://localhost:8000
   ```

### Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d --build
   ```

2. **View logs**
   ```bash
   docker-compose logs -f
   ```

3. **Stop the application**
   ```bash
   docker-compose down
   ```

## API Documentation

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload` | Upload a PDF document |
| POST | `/api/chat` | Send a message and get response |
| GET | `/api/documents` | List all uploaded documents |
| DELETE | `/api/documents/{id}` | Delete a document |
| GET | `/health` | Health check endpoint |

### Upload Document

```bash
curl -X POST "http://localhost:8000/api/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@document.pdf"
```

**Response:**
```json
{
  "success": true,
  "message": "Document uploaded successfully",
  "document_id": "uuid",
  "filename": "document.pdf",
  "pages": 10,
  "chunks": 25
}
```

### Chat

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "What is this document about?"}'
```

**Response:**
```json
{
  "response": "Based on the document...",
  "sources": ["excerpt 1...", "excerpt 2..."]
}
```

### Interactive API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    User Interface                        │
│                 (HTML/CSS/JavaScript)                    │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│                   FastAPI Backend                        │
│  ┌──────────┐  ┌──────────┐  ┌────────────────────────┐ │
│  │ Upload   │  │  Chat    │  │   Document Manager     │ │
│  │ API      │  │  API     │  │   (PDF Processing)     │ │
│  └──────────┘  └──────────┘  └────────────────────────┘ │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│                    RAG Pipeline                          │
│  ┌──────────┐  ┌──────────┐  ┌────────────────────────┐ │
│  │Embeddings│  │  FAISS   │  │   LLM (OpenAI)         │ │
│  │  Model   │  │  Index   │  │   Response Generation  │ │
│  └──────────┘  └──────────┘  └────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENROUTER_API_KEY` | - | OpenRouter API key (free at openrouter.ai) |
| `LLM_MODEL` | meta-llama/llama-3.2-3b-instruct:free | LLM model to use |
| `EMBEDDING_MODEL` | all-MiniLM-L6-v2 | Sentence transformer model |
| `MAX_FILE_SIZE` | 10485760 | Max upload size in bytes (10MB) |
| `CHUNK_SIZE` | 500 | Words per text chunk |
| `CHUNK_OVERLAP` | 50 | Overlap between chunks |
| `TOP_K_RESULTS` | 3 | Number of chunks to retrieve |

## AWS Deployment

See [docs/AWS_DEPLOYMENT.md](docs/AWS_DEPLOYMENT.md) for detailed AWS t3.micro deployment instructions.

### Quick AWS Setup

1. Launch EC2 t3.micro instance with Ubuntu
2. Install Docker
3. Clone repository
4. Configure `.env`
5. Run `docker-compose up -d`
6. Configure security group for port 8000

## Project Structure

```
docuchat/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── api/routes/          # API endpoints
│   ├── core/                # Core functionality
│   ├── models/              # Pydantic schemas
│   └── services/            # Business logic
├── static/                  # Frontend files
├── docs/                    # Documentation
├── uploads/                 # Uploaded PDFs
├── data/                    # Vector store
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## License

This project was created as an assessment for AppLab.

## Contact

For technical inquiries: Khurram.r@applab.qa
