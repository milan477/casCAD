#!/bin/bash
# ClAuDe Setup Script for macOS/Linux

echo "🚀 ClAuDe CAD Copilot - Setup Script"
echo "======================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16+ first."
    exit 1
fi

echo "✅ Python and Node.js found"

# Backend Setup
echo ""
echo "📦 Setting up Backend..."
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Copy env file
if [ ! -f .env ]; then
    cp .env.example .env
    echo "⚠️  .env file created. Please edit it and add your ANTHROPIC_API_KEY"
fi

cd ..

# Frontend Setup
echo ""
echo "⚡ Setting up Frontend..."
cd frontend

# Install dependencies
echo "Installing Node dependencies..."
npm install

cd ..

echo ""
echo "✅ Setup Complete!"
echo ""
echo "📋 Next Steps:"
echo "1. Edit backend/.env and add your ANTHROPIC_API_KEY"
echo "2. Start backend: cd backend && source venv/bin/activate && python main.py"
echo "3. In new terminal, start frontend: cd frontend && npm start"
echo "4. Open http://localhost:3000 in your browser"
echo ""
echo "Happy designing! 🎨"
