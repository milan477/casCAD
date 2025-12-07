import socket
import json
import logging
import subprocess
import time
import os
from typing import Dict, Any, Tuple

logger = logging.getLogger(__name__)

class FreeCADRemoteClient:
    """
    Connect to FreeCAD running as a remote macro server and execute code.
    
    FreeCAD must be started with:
    freecad --port 5005 &
    Or with macro server enabled in preferences.
    """
    
    def __init__(self, host: str = "localhost", port: int = 5005, auto_start: bool = True):
        self.host = host
        self.port = port
        self.socket = None
        self.auto_start = auto_start
        
        # Try to connect, or start FreeCAD if needed
        if not self._try_connect() and auto_start:
            self._start_freecad()
            time.sleep(3)  # Wait for FreeCAD to start
            self._try_connect()
    
    def _try_connect(self) -> bool:
        """Try to connect to FreeCAD server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(2)
            self.socket.connect((self.host, self.port))
            logger.info(f"Connected to FreeCAD at {self.host}:{self.port}")
            return True
        except (ConnectionRefusedError, socket.timeout, OSError) as e:
            logger.warning(f"Could not connect to FreeCAD: {e}")
            return False
    
    def _start_freecad(self):
        """Start FreeCAD in server mode"""
        try:
            freecad_path = "/Applications/FreeCAD.app/Contents/MacOS/FreeCAD"
            if not os.path.exists(freecad_path):
                logger.error(f"FreeCAD not found at {freecad_path}")
                return
            
            logger.info("Starting FreeCAD in server mode...")
            subprocess.Popen(
                [freecad_path, "--port", "5005"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except Exception as e:
            logger.error(f"Could not start FreeCAD: {e}")
    
    def execute_code(self, python_code: str) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Execute Python code in FreeCAD.
        
        Returns:
            (success, message, metadata)
        """
        if not self.socket:
            return False, "Not connected to FreeCAD", {"error": "disconnected"}
        
        try:
            # Wrap code with FreeCAD initialization
            wrapped_code = f"""
import FreeCAD as App
import Part
from FreeCAD import Vector

# Get or create document
doc = App.activeDocument()
if doc is None:
    doc = App.newDocument("Design")

# User code
{python_code}

# Recompute and refresh
doc.recompute()
App.Gui.updateGui()

# Return success
print("SUCCESS: Design created in FreeCAD")
"""
            
            # Send code to FreeCAD
            self.socket.sendall(wrapped_code.encode('utf-8'))
            
            # Receive response
            response = self.socket.recv(4096).decode('utf-8')
            
            success = "SUCCESS" in response or response.strip() == ""
            message = response if response else "Design created successfully in FreeCAD"
            
            return success, message, {
                "method": "socket",
                "host": self.host,
                "port": self.port,
                "code_length": len(python_code)
            }
        
        except Exception as e:
            logger.error(f"Error executing code in FreeCAD: {e}")
            return False, f"Error: {str(e)}", {"error": str(e)}
    
    def close(self):
        """Close connection to FreeCAD"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None


class FreeCADDirectExecutor:
    """
    Execute Python code directly by calling FreeCAD's Python interpreter.
    This creates a temporary file and executes it with FreeCAD's python.
    """
    
    def __init__(self):
        self.freecad_path = "/Applications/FreeCAD.app/Contents/MacOS/FreeCAD"
        self.freecad_python = "/Applications/FreeCAD.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
        self.temp_dir = "/tmp"
    
    def execute_code(self, python_code: str) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Execute code by creating a macro and running it with FreeCAD.
        """
        try:
            import tempfile
            
            # Create temporary macro file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, dir=self.temp_dir) as f:
                macro_path = f.name
                f.write(python_code)
            
            # Execute with FreeCAD
            result = subprocess.run(
                [self.freecad_path, "--run-macros", macro_path],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Clean up
            try:
                os.unlink(macro_path)
            except:
                pass
            
            success = result.returncode == 0
            message = result.stdout if result.stdout else "Macro executed"
            
            return success, message, {
                "method": "macro",
                "macro_path": macro_path,
                "returncode": result.returncode,
                "stderr": result.stderr[:200] if result.stderr else ""
            }
        
        except subprocess.TimeoutExpired:
            return False, "FreeCAD execution timed out", {"error": "timeout"}
        except Exception as e:
            logger.error(f"Error executing macro: {e}")
            return False, f"Error: {str(e)}", {"error": str(e)}


# Choose the executor based on availability
try:
    # First try socket connection
    _executor = FreeCADRemoteClient(auto_start=True)
    
    def execute_in_freecad(code: str) -> Tuple[bool, str, Dict[str, Any]]:
        return _executor.execute_code(code)

except Exception as e:
    logger.warning(f"Socket mode not available: {e}, falling back to macro mode")
    _executor = FreeCADDirectExecutor()
    
    def execute_in_freecad(code: str) -> Tuple[bool, str, Dict[str, Any]]:
        return _executor.execute_code(code)
