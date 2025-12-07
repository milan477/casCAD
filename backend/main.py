from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import logging
import json
import os
import sys
from datetime import datetime
import uuid
import base64

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from claude_handler import ClaudeCADHandler
from freecad_client import execute_in_freecad

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Initialize handlers
claude_handler = ClaudeCADHandler()

# ============== ROUTES ==============

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint with detailed status"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "perplexity_api": "ready",
        "freecad_generator": "ready"
    }), 200

@app.route('/api/design', methods=['POST'])
def create_design():
    """
    Create a design from a text description.
    
    Request JSON:
    {
        "description": "Create a cube 100mm on each side",
        "style": "simple",
        "units": "mm"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'description' not in data:
            return jsonify({"error": "Missing 'description' field"}), 400
        
        description = data.get('description', '')
        style = data.get('style', 'simple')
        units = data.get('units', 'mm')
        
        logger.info(f"Processing design request: {description}")
        
        # Parse the description using Claude
        parameters = claude_handler.parse_design_description(
            description,
            style=style,
            units=units
        )
        
        logger.info(f"Extracted parameters: {parameters}")
        
        # Generate FreeCAD script
        freecad_script = freecad_generator.generate_script(
            parameters,
            units=units
        )
        
        logger.info("FreeCAD script generated successfully")
        
        return jsonify({
            "design_id": str(uuid.uuid4()),
            "description": description,
            "parameters": parameters,
            "script": freecad_script,
            "status": "ready"
        }), 200
    
    except Exception as e:
        logger.error(f"Error processing design: {str(e)}")
        return jsonify({"error": str(e)}), 400

@app.route('/api/chat', methods=['POST'])
def chat_with_claude():
    """
    Interactive chat that executes FreeCAD designs.
    
    Request JSON:
    {
        "message": "Create a red cube 100mm on each side"
    }
    
    Response:
    {
        "response": "I'm creating a red cube...",
        "execution_result": {
            "success": true,
            "message": "Design created successfully",
            "metadata": {...}
        },
        "timestamp": "2025-12-05T15:21:17.499219"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({"error": "Missing 'message' field"}), 400
        
        message = data.get('message', '')
        
        logger.info(f"Processing chat message: {message}")
        
        # Get response from Claude with Python code
        ai_response = claude_handler.chat(message)
        
        logger.info(f"AI response: {ai_response}")
        
        execution_result = None
        
        # If code was generated, execute it in FreeCAD
        if ai_response.get("has_code") and ai_response.get("python_code"):
            logger.info("Executing generated Python code in FreeCAD")
            try:
                success, exec_message, metadata = execute_in_freecad(
                    ai_response["python_code"],
                    description=message
                )
                
                execution_result = {
                    "success": success,
                    "message": exec_message,
                    "metadata": metadata
                }
            except Exception as exec_error:
                logger.warning(f"FreeCAD execution failed (might not be running): {str(exec_error)}")
                execution_result = {
                    "success": False,
                    "message": f"FreeCAD not available: {str(exec_error)}. Code generated successfully but not executed.",
                    "metadata": {"freecad_unavailable": True}
                }
            
            logger.info(f"Execution result: {execution_result}")
        
        return jsonify({
            "response": ai_response.get("response", ""),
            "python_code": ai_response.get("python_code"),
            "execution_result": execution_result,
            "timestamp": datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        logger.error(f"Error processing chat: {str(e)}")
        return jsonify({"error": str(e)}), 400

@app.route('/api/decompose', methods=['POST'])
def decompose_assembly():
    """
    Analyze a project description and decompose it into sub-parts.
    
    Request JSON:
    {
        "description": "Create a desk with 4 legs and a top"
    }
    
    Response:
    {
        "success": true,
        "decomposition": {
            "project_name": "Desk",
            "description": "...",
            "parts": [...]
        }
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'description' not in data:
            return jsonify({"error": "Missing 'description' field"}), 400
        
        description = data.get('description', '')
        
        logger.info(f"Decomposing project: {description}")
        
        result = claude_handler.decompose_assembly(description)
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Error decomposing assembly: {str(e)}")
        return jsonify({"error": str(e)}), 400

@app.route('/api/generate-part', methods=['POST'])
def generate_part():
    """
    Generate FreeCAD code for a specific part.
    
    Request JSON:
    {
        "part_name": "Leg",
        "part_description": "Square wooden leg 40x40x800mm"
    }
    
    Response:
    {
        "success": true,
        "response": "Creating a wooden leg...",
        "python_code": "..."
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'part_name' not in data or 'part_description' not in data:
            return jsonify({"error": "Missing 'part_name' or 'part_description' field"}), 400
        
        part_name = data.get('part_name', '')
        part_description = data.get('part_description', '')
        
        logger.info(f"Generating code for part: {part_name}")
        
        result = claude_handler.generate_part_code(part_name, part_description)
        
        if result.get('success') and result.get('python_code'):
            # Execute the code in FreeCAD
            try:
                success, exec_message, metadata = execute_in_freecad(
                    result['python_code'],
                    description=part_name
                )
                
                result['execution'] = {
                    "success": success,
                    "message": exec_message,
                    "metadata": metadata
                }
            except Exception as exec_error:
                logger.warning(f"FreeCAD execution failed: {str(exec_error)}")
                result['execution'] = {
                    "success": False,
                    "message": f"FreeCAD not available: {str(exec_error)}",
                    "metadata": {"freecad_unavailable": True}
                }
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Error generating part: {str(e)}")
        return jsonify({"error": str(e)}), 400

@app.route('/api/create-assembly', methods=['POST'])
def create_assembly():
    """
    Create an assembly from multiple parts.
    
    Request JSON:
    {
        "parts": [
            {
                "id": "part_1",
                "name": "Leg",
                "description": "Square leg 40x40x800mm"
            }
        ]
    }
    
    Response:
    {
        "success": true,
        "parts": [
            {
                "id": "part_1",
                "name": "Leg",
                "status": "created",
                "message": "..."
            }
        ]
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'parts' not in data:
            return jsonify({"error": "Missing 'parts' field"}), 400
        
        parts = data.get('parts', [])
        
        logger.info(f"Creating assembly with {len(parts)} parts")
        
        results = []
        
        for part in parts:
            part_name = part.get('name', f"Part_{part.get('id', 'unknown')}")
            part_description = part.get('description', '')
            
            logger.info(f"Processing part: {part_name}")
            
            # Generate code for this part
            gen_result = claude_handler.generate_part_code(part_name, part_description)
            
            part_result = {
                "id": part.get('id'),
                "name": part_name,
                "status": "pending",
                "message": "",
                "code": gen_result.get('python_code')
            }
            
            # Execute if code was generated
            if gen_result.get('success') and gen_result.get('python_code'):
                try:
                    success, exec_message, metadata = execute_in_freecad(
                        gen_result['python_code'],
                        description=part_name
                    )
                    
                    part_result['status'] = 'created' if success else 'error'
                    part_result['message'] = exec_message
                    part_result['metadata'] = metadata
                except Exception as exec_error:
                    logger.warning(f"FreeCAD execution failed for {part_name}: {str(exec_error)}")
                    part_result['status'] = 'code_generated'
                    part_result['message'] = f"Code generated successfully. FreeCAD not available: {str(exec_error)}"
                    part_result['metadata'] = {"freecad_unavailable": True}
            else:
                part_result['status'] = 'error'
                part_result['message'] = gen_result.get('error', 'Failed to generate code')
            
            results.append(part_result)
        
        return jsonify({
            "success": True,
            "parts_count": len(parts),
            "parts": results
        }), 200
    
    except Exception as e:
        logger.error(f"Error creating assembly: {str(e)}")
        return jsonify({"error": str(e)}), 400

@app.route('/api/export-stl', methods=['POST'])
def export_stl():
    """
    Export the current FreeCAD design to STL format.
    
    Request JSON:
    {
        "description": "Create a cube"  (optional, for documentation)
    }
    
    Response:
    {
        "success": true,
        "stl_data": "base64 encoded STL data",
        "filename": "design.stl"
    }
    """
    try:
        data = request.get_json() or {}
        description = data.get("description", "design")
        
        logger.info("Exporting current design to STL")
        
        # Generate export code
        export_code = """
import FreeCAD
import Mesh
import os
import base64

try:
    # Get active document
    doc = FreeCAD.activeDocument()
    
    if not doc:
        raise Exception("No active document")
    
    # Get all bodies/objects
    bodies = [obj for obj in doc.Objects if hasattr(obj, 'Shape')]
    
    if not bodies:
        raise Exception("No shapes found in document")
    
    # Use first body
    body = bodies[0]
    
    # Create temporary STL file
    stl_path = "/tmp/freecad_export.stl"
    Mesh.export([body], stl_path)
    
    # Read and encode to base64
    with open(stl_path, 'rb') as f:
        stl_data = base64.b64encode(f.read()).decode('utf-8')
    
    # Clean up
    os.remove(stl_path)
    
    print(json.dumps({
        "status": "success",
        "message": "STL exported successfully",
        "stl_data": stl_data
    }))
    
except Exception as e:
    print(json.dumps({
        "status": "error",
        "message": str(e)
    }))
"""
        
        success, message, metadata = execute_in_freecad(
            export_code,
            description="Export to STL"
        )
        
        if success and metadata and 'stl_data' in str(metadata):
            # Try to extract STL data from metadata
            return jsonify({
                "success": True,
                "message": "Design exported successfully",
                "filename": f"{description.replace(' ', '_')}.stl",
                "metadata": metadata
            }), 200
        else:
            return jsonify({
                "success": False,
                "message": message or "Failed to export STL",
                "error": "Could not export the current design to STL"
            }), 400
        
    except Exception as e:
        logger.error(f"Error exporting STL: {str(e)}")
        return jsonify({"error": str(e)}), 400

@app.route('/')
def index():
    """Welcome endpoint"""
    return jsonify({
        "name": "ClAuDe - CAD Copilot API",
        "version": "2.0.0",
        "description": "AI-powered CAD copilot that executes designs in FreeCAD",
        "endpoints": {
            "GET /api/health": "Health check",
            "POST /api/chat": "Chat with AI and execute FreeCAD designs - NEW!"
        }
    }), 200

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Server error"}), 500

if __name__ == "__main__":
    # Run the Flask app
    port = int(os.getenv('BACKEND_PORT', 8000))
    host = os.getenv('BACKEND_HOST', '127.0.0.1')
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting ClAuDe Backend on {host}:{port}")
    app.run(host=host, port=port, debug=debug)
