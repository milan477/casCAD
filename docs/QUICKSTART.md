# Quick Start Guide

## 5-Minute Setup

### Step 1: Backend (2 minutes)
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
python main.py
```

### Step 2: Frontend (2 minutes)
In a new terminal:
```bash
cd frontend
npm install
npm start
```

### Step 3: Start Creating!
1. Open http://localhost:3000
2. Go to "Design" tab
3. Type: "Create a cube 100mm on each side"
4. Click "Create Design"
5. View the generated script on "Script" tab

## Using Generated Scripts in FreeCAD

1. Open FreeCAD
2. File → New
3. View → Panels → Python console
4. Copy the script from ClAuDe
5. Paste into Python console
6. Press Enter

Your 3D model appears instantly! 🎉

## Example Descriptions

### Simple
- "Create a cube 100mm"
- "Make a sphere 50mm radius"
- "Design a cylinder 30mm radius 100mm tall"

### Medium
- "Box 200x150x100mm with a 20mm hole"
- "Cylinder with 80mm outer and 60mm inner diameter"

### Ask Claude
- "What materials work best for this design?"
- "How can I optimize this for 3D printing?"
- "Show me alternative approaches"

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "API key error" | Add ANTHROPIC_API_KEY to .env |
| "Port 8000 in use" | Kill process: `lsof -ti:8000 \| xargs kill -9` |
| "Frontend won't load" | Check backend is running on :8000 |
| "FreeCAD script fails" | Open Python console first, check FreeCAD version |

## Next Steps

- Explore the Chat tab to discuss designs with Claude
- Check the Examples section in Design tab
- Read API.md for advanced integration
- Join our community for support

Enjoy creating! 🚀
