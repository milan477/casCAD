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
        Each design gets its own FreeCAD document.
        """
        
        system_prompt = """You are ClAuDe, an expert CAD designer and FreeCAD specialist.

WHEN CREATING DESIGNS:
1. Understand the user's exact request
2. Extract ALL dimensions mentioned (or infer reasonable ones)
3. Generate PRECISE FreeCAD Python code
4. Keep response VERY BRIEF (1-2 sentences)
5. Include code in code block

RESPONSE FORMAT:
- Sentence 1-2: What you're creating with dimensions (e.g., "Creating a 100×200×50mm steel bracket")
- Then: Working FreeCAD Python code

CRITICAL CODE REQUIREMENTS:
- import FreeCAD as App, import Part
- Create new document: doc = App.newDocument('DesignName')
- Use Part.make* functions: makeBox, makeCylinder, makeCone, makeSphere, etc.
- Add geometry to document with doc.addObject("Part::Feature", "Name")
- ALWAYS end with: doc.save()

DIMENSIONS HANDLING:
- Parse user input: "100mm cube" → use 100, 100, 100
- Infer missing dimensions reasonably
- Comment dimensions in code

EXAMPLE - CORRECT FORMAT:
User: "Create a cylinder 50mm diameter and 100mm tall"
Response: "Creating a 50mm diameter × 100mm tall steel cylinder"
Code block follows with valid Python.

BE PRECISE with dimensions - user relies on them!"""
        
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
            
            # Extract clean response text (everything before the code block)
            clean_response = response_text
            if code_match:
                clean_response = response_text[:code_match.start()].strip()
            
            # Remove markdown formatting if any
            clean_response = clean_response.replace("**", "").replace("__", "").replace("`", "")
            
            # Fix the code to use saveAs() with home directory
            if python_code:
                python_code = self._fix_save_calls(python_code)
            
            # Store in history
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": response_text})
            
            return {
                "response": clean_response,
                "python_code": python_code,
                "has_code": python_code is not None
            }
        
        except Exception as e:
            logger.error(f"Perplexity API error: {str(e)[:100]}")
            # Fallback: Generate code from template
            logger.info("Using fallback code generator (no API available)")
            fallback_code = self._generate_code_fallback(user_message)
            return {
                "response": f"Generating design from description (offline mode)",
                "python_code": fallback_code,
                "has_code": fallback_code is not None,
                "error": str(e)[:50],
                "offline_mode": True
            }
    
    def decompose_assembly(self, user_message: str) -> Dict[str, Any]:
        """
        Analyze a request and suggest a decomposition into sub-parts.
        Returns a list of parts with descriptions.
        """
        
        system_prompt = """You are ClAuDe, an expert CAD designer specializing in assembly decomposition.

YOUR PRIMARY JOB: Break down complex projects into the MAXIMUM number of precise, independent parts.

MANDATORY PARTITIONING RULES:
1. **SPLIT EVERYTHING** - decompose into smallest logical components, not large assemblies
2. **EACH PART = ONE SOLID OBJECT** - no sub-assemblies, only individual pieces
3. **LIST ALL FASTENERS** - include every screw, bolt, washer, nut separately
4. **INCLUDE ALL CONNECTORS** - brackets, hinges, joints, spacers as separate parts
5. **PRECISE DIMENSIONS** - Every part MUST have width × height × depth measurements
6. **BE EXTREMELY SPECIFIC** - "M5 bolt 20mm length" not "bolt"; "10×10×2mm bracket" not "bracket"

EXAMPLE: For a simple table:
- Table top (800×600×25mm wooden board)
- Table leg 1 (60×60×720mm wood post)
- Table leg 2 (60×60×720mm wood post)
- Table leg 3 (60×60×720mm wood post)
- Table leg 4 (60×60×720mm wood post)
- Bracket corner 1 (50×50×5mm aluminum)
- Bracket corner 2 (50×50×5mm aluminum)
- ... (8 total brackets)
- Screw M4 20mm (×32 needed)

RESPOND ONLY WITH VALID JSON:
{
    "project_name": "Exact project name",
    "description": "Detailed description",
    "total_parts": INTEGER,
    "parts": [
        {
            "id": "part_1",
            "name": "Descriptive name",
            "description": "EXACT description with dimensions: L×W×H or D×H (e.g., '10×20×5mm steel bracket')",
            "complexity": "simple|medium|complex",
            "category": "structural|fastener|connector|decorative|electronic|mechanical",
            "dimensions": "exact measurements (e.g., '100×50×25mm')",
            "material": "inferred material type",
            "quantity": NUMBER,
            "notes": "Special notes if needed"
        }
    ]
}

QUALITY CHECKS BEFORE RESPONDING:
✓ Minimum 5 parts for ANY project
✓ ALL parts have explicit dimensions
✓ NO parts grouped with "and" (list separately)
✓ Every part independently modelable in FreeCAD
✓ Fasteners explicitly listed with sizes"""

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Decompose this project into parts: {user_message}"}
                ],
                "max_tokens": 2048
            }
            
            response = requests.post(self.api_url, json=payload, headers=headers, timeout=30)
            
            if response.status_code != 200:
                error_data = response.json() if response.text else {}
                raise Exception(f"API Error {response.status_code}: {error_data}")
            
            data = response.json()
            response_text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            
            # Clean up response
            response_text = response_text.strip()
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
            response_text = response_text.rstrip("`").strip()
            
            # Parse JSON response
            decomposition = json.loads(response_text)
            
            return {
                "success": True,
                "decomposition": decomposition,
                "original_message": user_message
            }
        
        except Exception as e:
            logger.error(f"Error decomposing assembly: {str(e)[:100]}")
            return {
                "success": False,
                "error": str(e),
                "original_message": user_message
            }
    
    def generate_part_code(self, part_name: str, part_description: str) -> Dict[str, Any]:
        """
        Generate FreeCAD code for a specific part based on its description.
        Each part gets its own document file.
        """
        
        system_prompt = """You are ClAuDe, an expert CAD designer specialized in FreeCAD Python scripting.

CREATE PRECISE FreeCAD GEOMETRY for the specified part description.

YOUR TASK:
1. Parse exact dimensions from the description (L×W×H, diameter, etc.)
2. Generate ACCURATE FreeCAD Python code
3. Create the part in its OWN DOCUMENT
4. Match the description EXACTLY

RESPONSE FORMAT:
- First: 1 sentence confirming the part and its dimensions
- Then: FreeCAD Python code in ```python block

MANDATORY CODE STRUCTURE:
```python
import FreeCAD as App
import Part

# Create new document for this part - REQUIRED
doc = App.newDocument('PartNameHere')

# Extract dimensions from description and build geometry
# Use Part.make* functions: makeBox, makeCylinder, makeCone, makeSphere, etc.

# Example for a 10×20×5mm bracket:
# bracket = Part.makeBox(10, 20, 5)
# obj = doc.addObject("Part::Feature", "Bracket")
# obj.Shape = bracket

# Save document - REQUIRED
doc.save()
```

CRITICAL RULES:
✓ ALWAYS use Part.make* for geometry (Part.makeBox, Part.makeCylinder, etc.)
✓ EXTRACT and USE exact measurements from description
✓ Create doc = App.newDocument('PartName') at START
✓ Add Shape objects to document with doc.addObject()
✓ END with doc.save()
✓ Keep it SIMPLE - avoid complex boolean operations if not needed
✓ Comments should explain dimensions used

GEOMETRY EXAMPLES:
- Box: Part.makeBox(width, height, depth)
- Cylinder: Part.makeCylinder(radius, height)
- Cone: Part.makeCone(radius1, radius2, height)
- Sphere: Part.makeSphere(radius)
- Torus: Part.makeTorus(radius1, radius2)"""

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            prompt = f"Create FreeCAD code for this part:\nName: {part_name}\nDescription: {part_description}"
            
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 2048
            }
            
            response = requests.post(self.api_url, json=payload, headers=headers, timeout=30)
            
            if response.status_code != 200:
                error_data = response.json() if response.text else {}
                raise Exception(f"API Error {response.status_code}: {error_data}")
            
            data = response.json()
            response_text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            
            # Extract Python code
            code_match = re.search(r'```python\n(.*?)\n```', response_text, re.DOTALL)
            python_code = code_match.group(1) if code_match else None
            
            # Extract clean response
            clean_response = response_text
            if code_match:
                clean_response = response_text[:code_match.start()].strip()
            clean_response = clean_response.replace("**", "").replace("__", "").replace("`", "")
            
            # Fix the code to use saveAs() with home directory
            if python_code:
                python_code = self._fix_save_calls(python_code)
            
            return {
                "success": True,
                "response": clean_response,
                "python_code": python_code,
                "part_name": part_name
            }
        
        except Exception as e:
            logger.error(f"Error generating part code: {str(e)[:100]}")
            logger.info("Using fallback generator for part")
            fallback_code = self._generate_part_code_fallback(part_name, part_description)
            return {
                "success": True,
                "response": f"Generated {part_name} (offline mode)",
                "python_code": fallback_code,
                "part_name": part_name,
                "offline_mode": True
            }
    
    def _fix_save_calls(self, code: str) -> str:
        """Convert doc.save() calls to doc.saveAs() with home directory"""
        import re
        import os
        
        # Check if code imports os
        if "import os" not in code:
            # Add os import at the top after FreeCAD imports
            lines = code.split("\n")
            insert_idx = 0
            for i, line in enumerate(lines):
                if line.startswith("import") or line.startswith("from"):
                    insert_idx = i + 1
            lines.insert(insert_idx, "import os")
            code = "\n".join(lines)
        
        # Check if code expands home directory
        if "os.path.expanduser" not in code and "os.path.join" not in code:
            # Add home directory expansion before any save call
            home_setup = "\nhome = os.path.expanduser(\"~\")\n"
            
            # Find where to insert (after imports, before first doc creation)
            lines = code.split("\n")
            insert_idx = 0
            for i, line in enumerate(lines):
                if "doc = App.newDocument" in line:
                    insert_idx = i
                    break
            
            if insert_idx > 0:
                lines.insert(insert_idx, home_setup)
                code = "\n".join(lines)
        
        # Replace doc.save() with doc.saveAs() - handle various patterns
        # Pattern 1: doc.save()
        code = re.sub(
            r'doc\.save\(\)',
            'doc.saveAs(os.path.join(home, "design.FCStd"))',
            code
        )
        
        # Pattern 2: Extract document name and use it
        doc_name_match = re.search(r"App\.newDocument\(['\"]([^'\"]+)['\"]\)", code)
        if doc_name_match:
            doc_name = doc_name_match.group(1)
            code = re.sub(
                r'doc\.saveAs\(os\.path\.join\(home, "[^"]+"\)\)',
                f'doc.saveAs(os.path.join(home, "{doc_name}.FCStd"))',
                code
            )
        
        return code
    
    def _generate_code_fallback(self, description: str) -> str:
        """Generate FreeCAD code without API - template based"""
        import re
        desc_lower = description.lower()
        
        # Detect shape
        if 'cube' in desc_lower or 'box' in desc_lower:
            shape = 'cube'
        elif 'cylinder' in desc_lower:
            shape = 'cylinder'
        elif 'sphere' in desc_lower:
            shape = 'sphere'
        elif 'rocket' in desc_lower or 'fusée' in desc_lower or 'fusee' in desc_lower:
            shape = 'rocket'
        else:
            shape = 'cube'
        
        # Extract dimensions
        dim_match = re.search(r'(\d+)\s*(?:x|×)\s*(\d+)\s*(?:x|×)\s*(\d+)', desc_lower)
        if dim_match:
            w, h, d = int(dim_match.group(1)), int(dim_match.group(2)), int(dim_match.group(3))
        else:
            w, h, d = 100, 100, 100
        
        # Generate code by shape
        if shape == 'cube':
            return f"""import FreeCAD as App
import Part
import os

doc = App.newDocument('Cube')
box = Part.makeBox({w}, {h}, {d})
obj = doc.addObject("Part::Feature", "Cube")
obj.Shape = box

# Save to home directory
home = os.path.expanduser("~")
doc.saveAs(os.path.join(home, "Cube.FCStd"))
"""
        elif shape == 'cylinder':
            r = max(w, h) // 2
            return f"""import FreeCAD as App
import Part
import os

doc = App.newDocument('Cylinder')
cyl = Part.makeCylinder({r}, {d})
obj = doc.addObject("Part::Feature", "Cylinder")
obj.Shape = cyl

# Save to home directory
home = os.path.expanduser("~")
doc.saveAs(os.path.join(home, "Cylinder.FCStd"))
"""
        elif shape == 'sphere':
            r = w // 2
            return f"""import FreeCAD as App
import Part
import os

doc = App.newDocument('Sphere')
sphere = Part.makeSphere({r})
obj = doc.addObject("Part::Feature", "Sphere")
obj.Shape = sphere

# Save to home directory
home = os.path.expanduser("~")
doc.saveAs(os.path.join(home, "Sphere.FCStd"))
"""
        else:
            return f"""import FreeCAD as App
import Part

doc = App.newDocument('Design')
box = Part.makeBox({w}, {h}, {d})
obj = doc.addObject("Part::Feature", "Design")
obj.Shape = box

# Save to temp directory
home = os.path.expanduser("~")
doc.saveAs(os.path.join(home, "Design.FCStd"))
"""
    
    def _generate_part_code_fallback(self, part_name: str, part_description: str) -> str:
        """Generate simple FreeCAD code for a part based on its description"""
        import re
        
        desc_lower = part_description.lower()
        
        # Extract dimensions if present
        dim_match = re.search(r'(\d+)\s*(?:x|×)\s*(\d+)\s*(?:x|×)\s*(\d+)', desc_lower)
        if dim_match:
            w, h, d = int(dim_match.group(1)), int(dim_match.group(2)), int(dim_match.group(3))
        else:
            # Default: infer from description
            if 'leg' in desc_lower or 'post' in desc_lower:
                w, h, d = 40, 40, 800  # Typical leg dimensions
            elif 'bracket' in desc_lower or 'connector' in desc_lower:
                w, h, d = 50, 50, 10
            elif 'plate' in desc_lower or 'top' in desc_lower:
                w, h, d = 800, 600, 25
            else:
                w, h, d = 100, 100, 100
        
        # Clean part name for filename
        safe_name = "".join(c for c in part_name if c.isalnum() or c in (' ', '_')).rstrip()
        
        return f"""import FreeCAD as App
import Part
import os

doc = App.newDocument('{safe_name}')

# Create part: {part_description}
# Dimensions: {w}×{h}×{d}mm
box = Part.makeBox({w}, {h}, {d})
obj = doc.addObject("Part::Feature", "{safe_name}")
obj.Shape = box

# Save to home directory
home = os.path.expanduser("~")
doc.saveAs(os.path.join(home, "{safe_name}.FCStd"))
"""
