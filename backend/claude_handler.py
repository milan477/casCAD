import anthropic
import json
import logging
from typing import Dict, Any
from config import settings
import uuid

logger = logging.getLogger(__name__)

class ClaudeCADHandler:
    """Handles communication with Claude API for CAD design interpretation"""
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.model_name
        self.conversation_history = []
    
    async def parse_design_description(self, description: str, style: str = "functional", units: str = "mm") -> Dict[str, Any]:
        """
        Parse natural language description into design parameters.
        
        Args:
            description: Natural language description of the part
            style: Design style (functional, aesthetic, minimal, complex)
            units: Units (mm, cm, m, inches)
        
        Returns:
            Dictionary with extracted parameters
        """
        
        prompt = f"""You are an expert CAD designer. Analyze this design description and extract precise parameters for FreeCAD.

Design Description: {description}
Style: {style}
Units: {units}

Convert the description into a structured JSON with these parameters:
- shape_type: (cube, cylinder, sphere, box, cone, torus, etc.)
- dimensions: {{length, width, height, radius, diameter}} in {units}
- position: {{x, y, z}} origin point
- rotation: {{x, y, z}} in degrees
- features: list of additional features (holes, pockets, fillets, chamfers)
- material_type: (steel, aluminum, plastic, wood, etc.)
- color: RGB or color name
- description: brief summary

Respond ONLY with valid JSON, no extra text."""

        message = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        
        response_text = message.content[0].text
        
        # Parse JSON response
        try:
            parameters = json.loads(response_text)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse Claude response: {response_text}")
            # Fallback to basic parameters
            parameters = {
                "shape_type": "box",
                "dimensions": {"length": 100, "width": 100, "height": 100},
                "position": {"x": 0, "y": 0, "z": 0},
                "rotation": {"x": 0, "y": 0, "z": 0},
                "features": [],
                "material_type": "steel",
                "color": "gray"
            }
        
        # Add metadata
        parameters["id"] = f"design_{uuid.uuid4().hex[:8]}"
        parameters["description"] = description
        parameters["style"] = style
        parameters["units"] = units
        
        logger.info(f"Parsed parameters: {parameters}")
        return parameters
    
    async def chat(self, user_message: str) -> str:
        """
        Have a conversation with Claude about CAD design.
        
        Args:
            user_message: User's message
        
        Returns:
            Claude's response
        """
        
        system_prompt = """You are ClAuDe, an expert CAD designer and AI copilot specialized in FreeCAD.
You help users:
1. Describe parts in natural language that you convert to CAD models
2. Suggest design improvements
3. Answer questions about CAD modeling best practices
4. Help optimize designs for manufacturability

Be helpful, clear, and provide specific technical guidance when possible."""
        
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        message = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            system=system_prompt,
            messages=self.conversation_history
        )
        
        response_text = message.content[0].text
        
        self.conversation_history.append({
            "role": "assistant",
            "content": response_text
        })
        
        return response_text
