#!/bin/bash
# ClAuDe Quick Start Script

echo "🚀 Starting ClAuDe CAD Copilot..."
echo "================================="

# Start Backend
echo "Starting Backend (Port 8000)..."
cd backend
source venv/bin/activate
python main.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 2

# Start Frontend
echo "Starting Frontend (Port 3000)..."
cd ../frontend
npm start &
FRONTEND_PID=$!

echo ""
echo "✅ Services started!"
echo "- Backend: http://localhost:8000"
echo "- Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop all services"

wait $BACKEND_PID $FRONTEND_PID
