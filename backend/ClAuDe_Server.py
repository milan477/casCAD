#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ClAuDe FreeCAD Server - Thread-Safe Socket Server
Listens on port 5555 for Python code to execute
Avoids GUI operations from background threads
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

def get_or_create_doc():
    """Get existing document or create one - NOT from thread"""
    import FreeCAD as App
    
    doc = App.activeDocument()
    if not doc:
        # Create WITHOUT triggering GUI on thread
        # Use headless mode
        try:
            # This might still trigger GUI - we'll handle it
            doc = App.newDocument("Design")
        except:
            # If it fails, just use whatever document exists
            doc = App.activeDocument()
            if not doc:
                print("[ClAuDe] WARNING: Could not create document")
                return None
    return doc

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
        
        # Queue execution request - don't execute directly from thread
        # Keep socket open - it will close when response is sent
        execution_queue.put({
            'code': code,
            'client_socket': client_socket,
            'address': address
        })
        
        # Keep thread alive while waiting for execution
        # (socket will be closed by process_execution_queue after response)
        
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

def process_execution_queue():
    """Process queued code executions - runs periodically from main thread"""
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
                
                # Get document - doc must already exist
                doc = App.activeDocument()
                if not doc:
                    response = json.dumps({
                        "status": "error", 
                        "message": "No active document in FreeCAD"
                    })
                    print("[ClAuDe] ERROR: No active document")
                else:
                    # Prepare globals
                    exec_globals = {
                        'App': App,
                        'Part': Part,
                        'doc': doc,
                    }
                    
                    # Execute code
                    print("[ClAuDe] Executing code...")
                    exec(code, exec_globals)
                    doc.recompute()
                    
                    # Try GUI update
                    try:
                        if hasattr(App, 'Gui'):
                            App.Gui.updateGui()
                    except:
                        pass
                    
                    response = json.dumps({"status": "success", "message": "Code executed"})
                    print("[ClAuDe] ✓ Code executed successfully")
                    
            except Exception as e:
                error = str(e)
                print(f"[ClAuDe] ✗ Execution error: {error[:200]}")
                response = json.dumps({"status": "error", "message": error})
            
            # Send response
            try:
                print(f"[ClAuDe] Sending response to {address}...")
                client_socket.settimeout(5)
                client_socket.sendall(response.encode('utf-8'))
                print(f"[ClAuDe] ✓ Response sent")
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
    
    try:
        server_socket.bind(('127.0.0.1', PORT))
        server_socket.listen(5)
        server_socket.settimeout(0.5)
        print(f"[ClAuDe] ✓ Server listening on port {PORT}")
        
        while running:
            try:
                client_socket, address = server_socket.accept()
                # Handle client in thread but QUEUE execution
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
    print("\n" + "="*50)
    print("[ClAuDe] FreeCAD Server Starting...")
    print("="*50)
    
    # Create document BEFORE starting server (on main thread)
    try:
        import FreeCAD as App
        doc = App.activeDocument()
        if not doc:
            print("[ClAuDe] Creating initial document...")
            doc = App.newDocument("Design")
            print("[ClAuDe] ✓ Document created")
        else:
            print("[ClAuDe] ✓ Using existing document")
    except Exception as e:
        print(f"[ClAuDe] WARNING: Could not pre-create document: {e}")
    
    # Start server in background thread
    server_thread = threading.Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()
    
    print("[ClAuDe] ✓ Server started (listening on :5555)")
    print("[ClAuDe] Ready for commands from backend")
    print("="*50)
    
    # Main loop: process execution queue periodically
    try:
        while True:
            process_execution_queue()
            time.sleep(0.1)  # Check queue every 100ms
    except KeyboardInterrupt:
        running = False
        print("\n[ClAuDe] Shutting down...")
