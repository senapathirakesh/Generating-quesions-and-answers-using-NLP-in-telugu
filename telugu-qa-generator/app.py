from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
import uvicorn

from telugu_processor import TeluguProcessor

# Initialize FastAPI app
app = FastAPI(
    title="Telugu Q&A Generator API",
    description="API for generating Telugu question-answer pairs from text",
    version="1.0.0"
)

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Telugu processor
processor = TeluguProcessor()

# Request/Response models
class TextInput(BaseModel):
    text: str

class QAItem(BaseModel):
    question: str
    answer: str

class QAResponse(BaseModel):
    success: bool
    qa_pairs: List[QAItem]
    message: str = ""
    error: str = ""

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Telugu Q&A Generator API",
        "version": "1.0.0",
        "endpoints": {
            "POST /generate": "Generate Q&A pairs from Telugu text",
            "GET /health": "Check API health status"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Telugu Q&A Generator"}

@app.post("/generate", response_model=QAResponse)
async def generate_qa(input_data: TextInput):
    """
    Generate question-answer pairs from Telugu text
    
    Args:
        input_data: TextInput containing Telugu text
        
    Returns:
        QAResponse with generated Q&A pairs or error message
    """
    try:
        # Validate input text
        validation = processor.validate_telugu_text(input_data.text)
        if not validation["valid"]:
            return QAResponse(
                success=False,
                qa_pairs=[],
                error=validation["error"]
            )
        
        # Generate Q&A pairs
        qa_pairs = processor.generate_qa_pairs(input_data.text)
        
        if not qa_pairs:
            return QAResponse(
                success=False,
                qa_pairs=[],
                error="ప్రశ్నలను జనరేట్ చేయడంలో విఫలమైంది. దయచేసి వేరే పేరాను ప్రయత్నించండి."
            )
        
        # Convert to QAItem objects
        qa_items = [QAItem(question=pair["question"], answer=pair["answer"]) for pair in qa_pairs]
        
        return QAResponse(
            success=True,
            qa_pairs=qa_items,
            message=f"విజయవంతంగా {len(qa_items)} ప్రశ్నలు జనరేట్ చేయబడ్డాయి"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"ప్రాసెస్ చేయడంలో లోపం ఏర్పడింది: {str(e)}"
        )

@app.post("/test")
async def test_endpoint():
    """Test endpoint with sample Telugu text"""
    sample_text = "తెలంగాణ రాష్ట్రం 2014 లో ఏర్పడింది. హైదరాబాద్ ఈ రాష్ట్ర రాజధాని. రాము ఒక మంచి విద్యార్థి."
    
    try:
        qa_pairs = processor.generate_qa_pairs(sample_text)
        qa_items = [QAItem(question=pair["question"], answer=pair["answer"]) for pair in qa_pairs]
        
        return {
            "input_text": sample_text,
            "qa_pairs": qa_items,
            "total_questions": len(qa_items)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Test failed: {str(e)}"
        )

if __name__ == "__main__":
    # Run the FastAPI application
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True  # Auto-reload on code changes for development
    )
