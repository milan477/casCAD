import json
import logging
from typing import Dict, Any
import uuid
import requests
import re
from config import settings

logger = logging.getLogger(__name__)

class ClaudeCADHandler:
    """Handles communication with Perplexity API for CAD design interpretation"""
    
    def __init__(self):
        if not settings.perplexity_api_key:
            logger.warning("PERPLEXITY_API_KEY not set in configuration")
        self.api_key = settings.perplexity_api_key
        self.model = settings.model_name
        self.api_url = "https://api.perplexity.ai/chat/completions"
        self.conversation_history = []
    
    def parse_design_description(self, description: str, style: str = "functional", units: str = "mm") -> Dict[str, Any]:
        """
        Parse natural language description into design parameters using Perplexity.
        """
        
        # Try to use Perplexity API
        try:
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

            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": "You are an expert CAD designer specialized in FreeCAD. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 1024
            }
            
            response = requests.post(self.api_url, json=payload, headers=headers, timeout=30)
            
            # Check for errors
            if response.status_code != 200:
                error_data = response.json() if response.text else {}
                raise Exception(f"API Error {response.status_code}: {error_data}")
            
            data = response.json()
            response_text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            
            # Clean up response (remove markdown code blocks if present)
            response_text = response_text.strip()
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
            response_text = response_text.rstrip("`").strip()
            
            # Parse JSON response
            parameters = json.loads(response_text)
        except Exception as e:
            logger.warning(f"Perplexity API error: {str(e)[:100]}. Using fallback parameters.")
            # Fallback: Extract shape from description
            shape_type = "cube"
            if "cylinder" in description.lower():
                shape_type = "cylinder"
            elif "sphere" in description.lower():
                shape_type = "sphere"
            elif "cone" in description.lower():
                shape_type = "cone"
            
            # Extract dimensions if possible
            dimensions = {"length": 100, "width": 100, "height": 100}
            if "50" in description or "50mm" in description.lower():
                dimensions = {"length": 50, "width": 50, "height": 50}
            
            parameters = {
                "shape_type": shape_type,
                "dimensions": dimensions,
                "position": {"x": 0, "y": 0, "z": 0},
                "rotation": {"x": 0, "y": 0, "z": 0},
                "features": [],
                "material_type": "steel",
                "color": "red" if "red" in description.lower() else "gray"
            }
        
        # Add metadata
        parameters["id"] = f"design_{uuid.uuid4().hex[:8]}"
        parameters["description"] = description
        parameters["style"] = style
        parameters["units"] = units
        
        logger.info(f"Parsed parameters: {parameters}")
        return parameters
    
    def chat(self, user_message: str, context: str = "") -> Dict[str, Any]:
        """
        Have a conversation with Perplexity about CAD design.
        Returns both the response and extracted FreeCAD code if any.
        """
        
        system_prompt = """You are ClAuDe, an expert CAD designer and AI copilot specialized in FreeCAD.

When the user describes something to create, you MUST:
1. Understand their request
2. Generate VALID FreeCAD Python code that creates what they asked for
3. Return the code in a ```python block

Your response format should be:
- First: A brief explanation of what you're creating
- Then: The FreeCAD Python code in a ```python code block

IMPORTANT: The Python code must:
- Import FreeCAD: import FreeCAD as App, import Part
- DO NOT create a new document - the document 'doc' is already provided by the server
- Use the existing doc variable: doc is already available and is the active FreeCAD document
- Create the geometry using Part.makeBox, Part.makeCylinder, etc.
- Add the object to the document: doc.addObject("Part::Feature", "Object")
- Be complete and executable
- Do NOT include: doc = App.newDocument(...) - this will break the connection

Example - CORRECT way (doc already exists):
```python
import FreeCAD as App
import Part

# doc is already provided - DO NOT create new document
box = Part.makeBox(100, 100, 100)
box_obj = doc.addObject("Part::Feature", "Box")
box_obj.Shape = box
```

Always provide working code that can be directly executed on an existing document."""
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            # Build messages with history
            messages_with_system = [
                {"role": "system", "content": system_prompt}
            ]
            
            # Add conversation history
            for msg in self.conversation_history[-4:]:  # Keep last 2 exchanges
                messages_with_system.append(msg)
            
            # Add current message
            messages_with_system.append({"role": "user", "content": user_message})
            
            payload = {
                "model": self.model,
                "messages": messages_with_system,
                "max_tokens": 2048
            }
            
            response = requests.post(self.api_url, json=payload, headers=headers, timeout=30)
            
            # Check for errors
            if response.status_code != 200:
                error_data = response.json() if response.text else {}
                raise Exception(f"API Error {response.status_code}: {error_data}")
            
            data = response.json()
            response_text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            
            # Extract Python code from response
            code_match = re.search(r'```python\n(.*?)\n```', response_text, re.DOTALL)
            python_code = code_match.group(1) if code_match else None
            
            # Store in history
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": response_text})
            
            return {
                "response": response_text,
                "python_code": python_code,
                "has_code": python_code is not None
            }
        
        except Exception as e:
            logger.error(f"Perplexity API error: {str(e)[:100]}")
            return {
                "response": f"Sorry, I encountered an error: {str(e)[:100]}",
                "python_code": None,
                "has_code": False,
                "error": str(e)
            }
