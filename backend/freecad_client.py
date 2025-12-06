import socket
import json
import logging
import time
from typing import Tuple, Dict, Any

logger = logging.getLogger(__name__)

class FreeCADServerClient:
    """
    Connect to the FreeCAD Server macro and send commands for execution.
    
    The FreeCAD Server macro must be running inside FreeCAD first.
    Install it by:
    1. Copy ClAuDe_Server.py to ~/Library/Application Support/FreeCAD/Macros/
    2. Open FreeCAD
    3. Go to Macro > Execute macro > select ClAuDe_Server.py
    4. The server will start listening on port 5555
    """
    
    def __init__(self, host: str = "localhost", port: int = 5555):
        self.host = host
        self.port = port
        self.socket = None
        self.connected = False
        self._try_connect()
    
    def _try_connect(self) -> bool:
        """Try to connect to FreeCAD server"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(3)  # 3 second timeout for connection
            self.socket.connect((self.host, self.port))
            self.connected = True
            logger.info(f"✓ Connected to FreeCAD server at {self.host}:{self.port}")
            return True
        except (ConnectionRefusedError, socket.timeout, OSError) as e:
            logger.warning(f"✗ Could not connect to FreeCAD server: {e}")
            self.connected = False
            return False
    
    def execute_code(self, python_code: str, description: str = "") -> Tuple[bool, str, Dict[str, Any]]:
        """
        Send Python code to FreeCAD for execution via the server.
        
        Returns:
            (success, message, metadata)
        """
        
        # Try to reconnect if not connected
        if not self.connected:
            if not self._try_connect():
                return False, "FreeCAD server not running. Please start it first.", {
                    "status": "not_connected",
                    "instructions": "1. Open FreeCAD\n2. Go to Macro > Execute macro\n3. Select ClAuDe_Server.py from Macros folder\n4. The server will start listening on port 5555"
                }
        
        try:
            # Send code to server
            logger.info(f"[DEBUG] Sending {len(python_code)} chars to FreeCAD server...")
            self.socket.sendall(python_code.encode('utf-8'))
            logger.info("[DEBUG] Code sent successfully")
            
            # Set longer timeout for receiving response
            self.socket.settimeout(10)
            
            # Receive response
            logger.info("[DEBUG] Waiting for response from server...")
            response_data = self.socket.recv(4096).decode('utf-8')
            logger.info(f"[DEBUG] Received response: {response_data[:100]}")
            
            try:
                response = json.loads(response_data)
                success = response.get("status") == "success"
                message = response.get("message", "Unknown response")
                traceback_info = response.get("traceback", "")
            except json.JSONDecodeError:
                success = True
                message = response_data if response_data else "Code executed"
                traceback_info = ""
            
            logger.info(f"Response: {message}")
            
            return success, message, {
                "method": "socket_server",
                "host": self.host,
                "port": self.port,
                "status": "executed",
                "traceback": traceback_info[:200] if traceback_info else ""
            }
        
        except socket.error as e:
            logger.error(f"Socket error: {e}")
            self.connected = False
            return False, f"Connection error: {str(e)}", {"error": str(e), "status": "connection_error"}
        except Exception as e:
            logger.error(f"Error: {e}")
            return False, f"Error: {str(e)}", {"error": str(e)}
    
    def close(self):
        """Close connection"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.connected = False


# Global client instance
_client = FreeCADServerClient()

def execute_in_freecad(code: str, description: str = "") -> Tuple[bool, str, Dict[str, Any]]:
    """Execute code in FreeCAD via server"""
    return _client.execute_code(code, description)
