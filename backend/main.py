from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import json
import os
import sys
from datetime import datetime
import uuid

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
            success, exec_message, metadata = execute_in_freecad(
                ai_response["python_code"],
                description=message
            )
            
            execution_result = {
                "success": success,
                "message": exec_message,
                "metadata": metadata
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

@app.route('/', methods=['GET'])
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
