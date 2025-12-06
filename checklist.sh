#!/bin/bash
# ClAuDe - Pre-Flight Checklist Script

echo "🚀 ClAuDe - PRE-FLIGHT CHECKLIST"
echo "=================================="
echo ""

# Check Python
echo "Checking Python..."
if command -v python3 &> /dev/null; then
    python_version=$(python3 --version)
    echo "✅ $python_version"
else
    echo "❌ Python 3 not found. Install from https://www.python.org"
    exit 1
fi

# Check Node.js
echo ""
echo "Checking Node.js..."
if command -v node &> /dev/null; then
    node_version=$(node --version)
    echo "✅ Node $node_version"
else
    echo "❌ Node.js not found. Install from https://nodejs.org"
    exit 1
fi

# Check FreeCAD
echo ""
echo "Checking FreeCAD..."
if command -v FreeCAD &> /dev/null; then
    echo "✅ FreeCAD found"
else
    echo "⚠️  FreeCAD not found in PATH. You can still use the CLI but won't be able to run scripts yet."
    echo "    Install from https://www.freecad.org"
fi

# Check project structure
echo ""
echo "Checking project structure..."
if [ -d "backend" ] && [ -f "backend/main.py" ]; then
    echo "✅ Backend directory found"
else
    echo "❌ Backend directory missing"
    exit 1
fi

if [ -d "frontend" ] && [ -f "frontend/package.json" ]; then
    echo "✅ Frontend directory found"
else
    echo "❌ Frontend directory missing"
    exit 1
fi

if [ -d "docs" ]; then
    echo "✅ Documentation directory found"
else
    echo "❌ Documentation directory missing"
    exit 1
fi

# Check environment file
echo ""
echo "Checking configuration..."
if [ -f "backend/.env" ]; then
    if grep -q "ANTHROPIC_API_KEY" backend/.env; then
        if grep -q "ANTHROPIC_API_KEY=sk-" backend/.env; then
            echo "✅ ANTHROPIC_API_KEY configured"
        else
            echo "⚠️  ANTHROPIC_API_KEY exists but may not be valid (should start with 'sk-')"
        fi
    else
        echo "❌ ANTHROPIC_API_KEY not found in backend/.env"
        echo "    Edit: nano backend/.env"
        exit 1
    fi
else
    echo "⚠️  backend/.env not found. Creating from template..."
    if [ -f "backend/.env.example" ]; then
        cp backend/.env.example backend/.env
        echo "✅ Created backend/.env - Now edit it: nano backend/.env"
        exit 1
    fi
fi

# Port availability
echo ""
echo "Checking ports..."
if ! lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "✅ Port 8000 available"
else
    echo "⚠️  Port 8000 is in use. Kill: lsof -ti:8000 | xargs kill -9"
fi

if ! lsof -Pi :3000 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "✅ Port 3000 available"
else
    echo "⚠️  Port 3000 is in use. Kill: lsof -ti:3000 | xargs kill -9"
fi

# Summary
echo ""
echo "=================================="
echo "✨ CHECKLIST COMPLETE!"
echo "=================================="
echo ""
echo "📋 Next steps:"
echo "1. Setup dependencies: ./setup.sh"
echo "2. Start services: ./start.sh"
echo "3. Open browser: http://localhost:3000"
echo ""
echo "🎉 Happy designing!"
