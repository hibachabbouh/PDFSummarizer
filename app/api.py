"""
FastAPI Backend for PDF Summarizer
Deployment-ready API endpoints for PDF summarization
"""

import os
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import tempfile
import shutil

from dotenv import load_dotenv

from service import PDFSummarizer

# Load environment variables from .env in project root
project_root = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=project_root / ".env")

# Initialize FastAPI app
app = FastAPI(
    title="PDF Summarizer API",
    description="API for summarizing PDF documents using LangChain",
    version="1.0.0"
)

# Add CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class SummarizationRequest(BaseModel):
    method: str = "map_reduce"  # stuff, map_reduce, or refine
    custom_prompts: Optional[dict] = None

class SummarizationResponse(BaseModel):
    summary: str
    method: str
    pages_processed: int

class HealthResponse(BaseModel):
    status: str
    version: str

# Initialize PDF Summarizer
summarizer = PDFSummarizer(
    model_name=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
    temperature=float(os.getenv("TEMPERATURE", "0")),
    chunk_size=int(os.getenv("CHUNK_SIZE", "1000")),
    chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "200"))
)

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": "1.0.0"
    }

@app.post("/summarize", response_model=SummarizationResponse)
async def summarize_pdf(
    file: UploadFile = File(...),
    request: SummarizationRequest = None
):
    """
    Summarize a PDF file
    
    Args:
        file: PDF file to summarize
        request: Summarization options (method, custom_prompts)
    
    Returns:
        SummarizationResponse with summary and metadata
    """
    if request is None:
        request = SummarizationRequest()
    
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    temp_dir = None
    try:
        # Save uploaded file temporarily
        temp_dir = tempfile.mkdtemp()
        temp_path = os.path.join(temp_dir, file.filename)
        
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Perform summarization
        summary = summarizer.summarize(
            pdf_path=temp_path,
            method=request.method,
            custom_prompts=request.custom_prompts
        )
        
        # Get page count
        docs = summarizer.load_pdf(temp_path)
        pages_processed = len(docs)
        
        return {
            "summary": summary,
            "method": request.method,
            "pages_processed": pages_processed
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # Clean up temporary files
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

@app.get("/methods")
async def get_methods():
    """Get available summarization methods"""
    return {
        "methods": [
            {
                "name": "stuff",
                "description": "Combine all content at once. Best for small documents."
            },
            {
                "name": "map_reduce",
                "description": "Summarize each chunk, then combine. Best for large documents."
            },
            {
                "name": "refine",
                "description": "Iteratively refine summary. Good for detailed, nuanced summaries."
            }
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000"))
    )
