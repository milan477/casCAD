import logging
import tempfile
import subprocess
import os
import json
import re
from typing import Dict, Any, Tuple

logger = logging.getLogger(__name__)

class FreeCADExecutor:
    """Executes FreeCAD Python scripts and returns results"""
    
    def __init__(self):
        self.freecad_path = self._find_freecad()
        self.temp_dir = tempfile.mkdtemp(prefix="freecad_")
    
    def _find_freecad(self) -> str:
        """Find FreeCAD executable path"""
        # Try common paths
        common_paths = [
            "/Applications/FreeCAD.app/Contents/MacOS/FreeCAD",
            "/usr/bin/freecad",
            "/usr/local/bin/freecad",
            "freecad"
        ]
        
        for path in common_paths:
            if os.path.exists(path) or path == "freecad":
                return path
        
        logger.warning("FreeCAD not found in common paths")
        return "freecad"  # Fallback
    
    def execute_script(self, python_code: str, description: str = "") -> Tuple[bool, str, Dict[str, Any]]:
        """
        Execute FreeCAD Python script and return result.
        
        Returns:
            (success, message, metadata)
        """
        try:
            # Create a temporary Python file
            script_path = os.path.join(self.temp_dir, "design.py")
            
            # Wrap the code to handle FreeCAD imports
            wrapped_code = f"""
import sys
import json

# Try to import FreeCAD
try:
    import FreeCAD as App
    import Part
    from FreeCAD import Vector
    freecad_available = True
except ImportError:
    freecad_available = False
    print(f"WARNING: FreeCAD not available (running in test mode)")

# User code
{python_code}

# Return success
print(json.dumps({{"success": true, "message": "Design created successfully", "freecad_available": freecad_available}}))
"""
            
            with open(script_path, 'w') as f:
                f.write(wrapped_code)
            
            # Execute the script
            result = subprocess.run(
                [self.freecad_path, "--python", script_path],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout + result.stderr
            logger.info(f"FreeCAD execution output: {output[:200]}")
            
            # Try to parse JSON from output
            try:
                # Find JSON in output
                json_match = re.search(r'\{.*\}', output, re.DOTALL)
                if json_match:
                    result_data = json.loads(json_match.group())
                    return True, result_data.get("message", "Design executed"), {
                        "output": output,
                        "script_path": script_path,
                        "freecad_available": result_data.get("freecad_available", True)
                    }
            except json.JSONDecodeError:
                pass
            
            # If no JSON found but no error
            if result.returncode == 0:
                return True, "Design executed successfully (output not parsed)", {
                    "output": output,
                    "script_path": script_path
                }
            else:
                return False, f"FreeCAD execution failed: {output}", {
                    "output": output,
                    "script_path": script_path
                }
        
        except subprocess.TimeoutExpired:
            return False, "FreeCAD execution timed out (>30s)", {"error": "timeout"}
        except Exception as e:
            logger.error(f"FreeCAD execution error: {str(e)}")
            return False, f"Error: {str(e)}", {"error": str(e)}
    
    def cleanup(self):
        """Clean up temporary files"""
        import shutil
        try:
            shutil.rmtree(self.temp_dir)
        except Exception as e:
            logger.warning(f"Could not clean up temp dir: {e}")
