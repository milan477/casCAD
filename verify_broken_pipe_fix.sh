#!/bin/bash
# Quick Test Script for Broken Pipe Fixes

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     BROKEN PIPE FIX - QUICK VERIFICATION                  ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check macro fixes
echo "🔍 Checking Macro Fixes..."
if grep -q "SO_LINGER" "/Users/maximedenis/Library/Mobile Documents/com~apple~CloudDocs/Documents/UC Berkeley/ClAuDe/ClAuDe/backend/ClAuDe_Server_Stable.py"; then
    echo "   ✓ SO_LINGER socket option added"
else
    echo "   ✗ SO_LINGER NOT found - macro may not be updated"
fi

if grep -q "client_socket.send(" "/Users/maximedenis/Library/Mobile Documents/com~apple~CloudDocs/Documents/UC Berkeley/ClAuDe/ClAuDe/backend/ClAuDe_Server_Stable.py"; then
    echo "   ✓ Proper send() loop implemented"
else
    echo "   ✗ send() loop NOT found"
fi

if grep -q "shutdown(socket.SHUT_WR)" "/Users/maximedenis/Library/Mobile Documents/com~apple~CloudDocs/Documents/UC Berkeley/ClAuDe/ClAuDe/backend/ClAuDe_Server_Stable.py"; then
    echo "   ✓ Graceful shutdown implemented"
else
    echo "   ✗ Graceful shutdown NOT found"
fi

echo ""
echo "🔍 Checking Client Fixes..."
if grep -q "SO_LINGER" "/Users/maximedenis/Library/Mobile Documents/com~apple~CloudDocs/Documents/UC Berkeley/ClAuDe/ClAuDe/backend/freecad_client.py"; then
    echo "   ✓ SO_LINGER in client socket"
else
    echo "   ✗ SO_LINGER NOT found in client"
fi

if grep -q "if not response_data:" "/Users/maximedenis/Library/Mobile Documents/com~apple~CloudDocs/Documents/UC Berkeley/ClAuDe/ClAuDe/backend/freecad_client.py"; then
    echo "   ✓ Broken pipe handling implemented"
else
    echo "   ✗ Broken pipe handling NOT found"
fi

echo ""
echo "🔍 Checking FreeCAD Macro Installation..."
if [ -f ~/Library/Application\ Support/FreeCAD/Macros/ClAuDe_Server_Stable.py ]; then
    echo "   ✓ Macro installed in FreeCAD Macros folder"
else
    echo "   ✗ Macro NOT found in FreeCAD folder"
fi

echo ""
echo "════════════════════════════════════════════════════════════"
echo ""
echo "NEXT STEPS:"
echo "1. Close FreeCAD completely"
echo "2. Reopen FreeCAD"
echo "3. Macro → Execute macro → ClAuDe_Server_Stable.py"
echo "4. Send multiple design requests via chat"
echo ""
echo "Expected: All requests work, no broken pipe errors"
echo "════════════════════════════════════════════════════════════"
