#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ClAuDe FreeCAD Server - Stable Multi-Request Version
Reuses same document - no crashes between requests
"""

import socket
import threading
import json
import sys
import time
from queue import Queue

PORT = 5555
server_socket = None
running = True
execution_queue = Queue()
global_doc = None  # Reuse document across requests

def handle_client(client_socket, address):
    """Handle a single client connection from a thread"""
    try:
        print(f"[ClAuDe] ✓ Client connected: {address}")
        client_socket.settimeout(10)
        
        # Receive code
        data = client_socket.recv(8192)
        if not data:
            print("[ClAuDe] No data received")
            return
        
        code = data.decode('utf-8')
        print(f"[ClAuDe] Received {len(code)} bytes of code")
        
        # Queue execution request
        execution_queue.put({
            'code': code,
            'client_socket': client_socket,
            'address': address
        })
        
    except socket.timeout:
        print("[ClAuDe] Client timeout - no data received within 10s")
        try:
            client_socket.close()
        except:
            pass
    except Exception as e:
        print(f"[ClAuDe] Client error: {e}")
        try:
            client_socket.close()
        except:
            pass

def safe_exec(code, doc, app):
    """Execute code safely in document context"""
    try:
        # Wrap user code to ensure doc is available
        safe_code = f"""
import FreeCAD as App
import Part

# Make sure doc is in scope
doc = _doc_ref
app = _app_ref

# User code below:
{code}
"""
        # Execute with safe namespace
        namespace = {
            '_doc_ref': doc,
            '_app_ref': app,
            'App': app,
            'Part': __import__('Part'),
            'doc': doc,
        }
        
        exec(safe_code, namespace)
        return True, "Success"
        
    except Exception as e:
        error_msg = str(e)
        print(f"[ClAuDe] Execution error: {error_msg[:200]}")
        return False, error_msg

def process_execution_queue():
    """Process queued code executions - runs from main thread"""
    global global_doc
    
    try:
        while not execution_queue.empty():
            task = execution_queue.get_nowait()
            code = task['code']
            client_socket = task['client_socket']
            address = task['address']
            
            print(f"[ClAuDe] Processing code from {address}")
            
            try:
                import FreeCAD as App
                import Part
                
                # Use global document - never create new ones
                if global_doc is None:
                    print("[ClAuDe] ERROR: No document loaded")
                    response = json.dumps({
                        "status": "error",
                        "message": "No active document in FreeCAD"
                    })
                else:
                    print("[ClAuDe] Executing code...")
                    
                    # Execute safely
                    success, message = safe_exec(code, global_doc, App)
                    
                    if success:
                        # Recompute document
                        try:
                            global_doc.recompute()
                            print("[ClAuDe] ✓ Document recomputed")
                        except Exception as e:
                            print(f"[ClAuDe] Recompute warning: {e}")
                        
                        # Update GUI
                        try:
                            if hasattr(App, 'Gui'):
                                App.Gui.updateGui()
                        except:
                            pass
                        
                        response = json.dumps({
                            "status": "success",
                            "message": "Code executed successfully"
                        })
                        print("[ClAuDe] ✓ Code executed")
                    else:
                        response = json.dumps({
                            "status": "error",
                            "message": message
                        })
                        print(f"[ClAuDe] ✗ Error: {message[:100]}")
                        
            except Exception as e:
                error = str(e)
                print(f"[ClAuDe] ✗ Execution error: {error[:200]}")
                response = json.dumps({"status": "error", "message": error})
            
            # Send response with proper shutdown sequence
            try:
                print(f"[ClAuDe] Sending response to {address}...")
                client_socket.settimeout(3)  # 3 sec timeout for send
                
                # Use send() instead of sendall() to handle partial writes better
                response_bytes = response.encode('utf-8')
                total_sent = 0
                while total_sent < len(response_bytes):
                    try:
                        sent = client_socket.send(response_bytes[total_sent:])
                        if sent == 0:
                            raise RuntimeError("Socket connection broken during send")
                        total_sent += sent
                    except socket.timeout:
                        if total_sent < len(response_bytes):
                            raise  # Re-raise only if not everything was sent
                        break  # OK to timeout after sending all data
                        
                print(f"[ClAuDe] ✓ Response sent ({total_sent} bytes)")
                
                # Proper graceful close: signal end, wait, then close
                try:
                    client_socket.shutdown(socket.SHUT_WR)
                except (OSError, socket.error):
                    pass  # Connection may already be closed by client
                time.sleep(0.05)  # Brief wait for client to receive
                    
            except socket.timeout:
                print(f"[ClAuDe] Timeout sending response to {address}")
            except Exception as e:
                print(f"[ClAuDe] ERROR sending response: {e}")
            finally:
                try:
                    client_socket.close()
                except:
                    pass
                
    except Exception as e:
        print(f"[ClAuDe] Queue processing error: {e}")

def run_server():
    """Main server loop - accepts connections in background thread"""
    global server_socket, running
    
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b'\x00\x00\x00\x00\x00\x00\x00\x00')
    # Prevent TIME_WAIT state that blocks rapid reconnects
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b'\x00\x00\x00\x00\x00\x00\x00\x00')
    
    try:
        server_socket.bind(('127.0.0.1', PORT))
        server_socket.listen(5)
        server_socket.settimeout(0.5)
        print(f"[ClAuDe] ✓ Server listening on port {PORT}")
        
        while running:
            try:
                client_socket, address = server_socket.accept()
                thread = threading.Thread(target=handle_client, args=(client_socket, address))
                thread.daemon = True
                thread.start()
            except socket.timeout:
                pass
            except:
                break
    
    except Exception as e:
        print(f"[ClAuDe] ✗ Server error: {e}")
    finally:
        try:
            server_socket.close()
        except:
            pass
        print("[ClAuDe] Server stopped")

# Start server in background thread
if __name__ == "__main__":
    print("\n" + "="*60)
    print("[ClAuDe] FreeCAD Server Starting (Stable Multi-Request)...")
    print("="*60)
    
    # Setup document - ONCE at startup
    try:
        import FreeCAD as App
        
        # Get or create document
        global_doc = App.activeDocument()
        if not global_doc:
            print("[ClAuDe] Creating initial document...")
            global_doc = App.newDocument("ClAuDe_Design")
            print("[ClAuDe] ✓ Document created: ClAuDe_Design")
        else:
            print(f"[ClAuDe] ✓ Using existing document: {global_doc.Name}")
        
        # Clear any existing objects (clean slate)
        try:
            for obj in global_doc.Objects:
                global_doc.removeObject(obj.Name)
            print("[ClAuDe] ✓ Document cleared")
        except:
            pass
            
    except Exception as e:
        print(f"[ClAuDe] ERROR initializing document: {e}")
        print("[ClAuDe] WARNING: Server starting without document!")
    
    # Start server in background thread
    server_thread = threading.Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()
    
    print("[ClAuDe] ✓ Server started (listening on :5555)")
    print("[ClAuDe] Ready for multiple requests")
    print("[ClAuDe] Document will be reused across requests (no crashes!)")
    print("="*60)
    
    # Main loop: process execution queue periodically
    try:
        while True:
            process_execution_queue()
            time.sleep(0.1)  # Check queue every 100ms
    except KeyboardInterrupt:
        running = False
        print("\n[ClAuDe] Shutting down...")
