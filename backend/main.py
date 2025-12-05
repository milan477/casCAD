from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import logging
from typing import Optional
import os
import sys

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import settings
from claude_handler import ClaudeCADHandler
from freecad_generator import FreeCADScriptGenerator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="ClAuDe - CAD Copilot API",
    description="AI-powered CAD design assistant for FreeCAD",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize handlers
claude_handler = ClaudeCADHandler()
freecad_generator = FreeCADScriptGenerator()

# Request/Response models
class DesignRequest(BaseModel):
    description: str
    style: Optional[str] = "functional"
    units: Optional[str] = "mm"

class DesignResponse(BaseModel):
    design_id: str
    description: str
    parameters: dict
    freecad_script: str
    status: str

class ChatMessage(BaseModel):
    content: str
    role: str = "user"

class ChatResponse(BaseModel):
    response: str
    design_suggestions: Optional[list] = None

# Routes
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "name": "ClAuDe - CAD Copilot",
        "status": "running",
        "version": "1.0.0"
    }

@app.post("/api/design", response_model=DesignResponse)
async def create_design(request: DesignRequest):
    """
    Create a design from a text description.
    
    Args:
        description: Natural language description of the part
        style: Design style (functional, aesthetic, minimal, complex)
        units: Units to use (mm, cm, m, inches)
    
    Returns:
        DesignResponse with parameters and FreeCAD script
    """
    try:
        logger.info(f"Processing design request: {request.description}")
        
        # Parse the description using Claude
        parameters = await claude_handler.parse_design_description(
            request.description,
            style=request.style,
            units=request.units
        )
        
        logger.info(f"Extracted parameters: {parameters}")
        
        # Generate FreeCAD script
        freecad_script = freecad_generator.generate_script(
            parameters,
            units=request.units
        )
        
        logger.info("FreeCAD script generated successfully")
        
        return DesignResponse(
            design_id=parameters.get("id", "design_001"),
            description=request.description,
            parameters=parameters,
            freecad_script=freecad_script,
            status="ready"
        )
    
    except Exception as e:
        logger.error(f"Error processing design: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/chat", response_model=ChatResponse)
async def chat_with_claude(message: ChatMessage):
    """
    Chat with Claude about CAD design.
    
    Args:
        content: User message
        role: Message role (user, assistant)
    
    Returns:
        ChatResponse with Claude's response
    """
    try:
        logger.info(f"Processing chat message: {message.content}")
        
        response = await claude_handler.chat(message.content)
        
        return ChatResponse(
            response=response,
            design_suggestions=[]
        )
    
    except Exception as e:
        logger.error(f"Error processing chat: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint with detailed status"""
    return {
        "status": "healthy",
        "claude_api": "ready",
        "freecad_generator": "ready"
    }

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=settings.backend_host,
        port=settings.backend_port,
        reload=(settings.environment == "development")
    )
