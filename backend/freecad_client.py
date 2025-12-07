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
        # Close existing socket if any
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None
        
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            # Prevent TIME_WAIT on rapid reconnects
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b'\x00\x00\x00\x00\x00\x00\x00\x00')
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
        
        # Always try to reconnect for each request (broken pipe fix)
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
            
            # Receive response with proper broken pipe handling
            logger.info("[DEBUG] Waiting for response from server...")
            try:
                response_data = self.socket.recv(4096).decode('utf-8')
                
                # Empty response = broken pipe (connection closed by server)
                if not response_data:
                    logger.warning("[DEBUG] Connection closed by server (broken pipe)")
                    self.connected = False
                    # Mark for reconnect on next try
                    return True, "Code executed (connection closed after sending)", {
                        "method": "socket_server",
                        "status": "executed_no_response",
                        "note": "Server closed connection after sending code"
                    }
                    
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
                
            except socket.timeout:
                logger.warning("[DEBUG] Timeout waiting for response (server may still be processing)")
                self._close_socket()  # Clean up socket
                return True, "Code sent (timeout waiting for response - server may still be processing)", {
                    "method": "socket_server",
                    "status": "timeout",
                    "note": "Server didn't respond within timeout but code may have executed"
                }
            except socket.error as e:
                logger.error(f"Socket recv error: {e}")
                self._close_socket()  # Clean up socket
                return False, f"Socket error receiving response: {str(e)}", {
                    "error": str(e),
                    "status": "socket_error"
                }
        
        except BrokenPipeError as e:
            logger.error(f"Broken pipe error: {e}")
            self._close_socket()
            return False, "Connection broken. FreeCAD server may have restarted.", {"error": str(e), "status": "broken_pipe"}
        except socket.error as e:
            logger.error(f"Socket error: {e}")
            self._close_socket()
            return False, f"Connection error: {str(e)}", {"error": str(e), "status": "connection_error"}
        except Exception as e:
            logger.error(f"Error: {e}")
            self._close_socket()
            return False, f"Error: {str(e)}", {"error": str(e)}
    
    def _close_socket(self):
        """Properly close socket"""
        self.connected = False
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None
    
    def close(self):
        """Close connection"""
        self._close_socket()


# Global client instance
_client = FreeCADServerClient()

def execute_in_freecad(code: str, description: str = "") -> Tuple[bool, str, Dict[str, Any]]:
    """Execute code in FreeCAD via server"""
    return _client.execute_code(code, description)
