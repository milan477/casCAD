# ClAuDe - AI CAD Copilot for FreeCAD

## Overview

**ClAuDe** is an intelligent copilot for FreeCAD that uses Claude AI to convert natural language descriptions into CAD models. Simply describe the part you want to create, and ClAuDe will generate a working FreeCAD Python script.

## Features

- 🤖 **Natural Language Processing**: Describe your part in plain English
- 🎨 **Automatic Script Generation**: Creates FreeCAD-compatible Python scripts
- 💬 **Interactive Chat**: Ask ClAuDe questions about CAD design
- 📦 **Multiple Shape Types**: Supports cubes, cylinders, spheres, cones, and more
- 🎯 **Smart Parameters Extraction**: Automatically extracts dimensions and properties
- 📥 **Easy Export**: Download generated scripts for immediate use
- 🔄 **Real-time Iteration**: Refine designs through conversation

## Architecture

### Backend (Python FastAPI)
- **API Server**: RESTful API for design generation and chat
- **Claude Integration**: Uses Claude 3.5 Sonnet for AI processing
- **FreeCAD Generator**: Converts parameters to Python scripts
- **Parameter Parser**: Extracts design information from descriptions

### Frontend (React)
- **Design Form**: Submit design descriptions
- **Chat Interface**: Interactive conversation with ClAuDe
- **Script Viewer**: View and download generated scripts
- **State Management**: Zustand for global design storage

### Scripts
- **FreeCAD Python Executor**: Runs scripts in FreeCAD environment
- **Example Scripts**: Demonstrations of common shapes and features

## Installation

### Prerequisites
- Python 3.8+
- Node.js 16+ and npm
- FreeCAD 0.20+
- Anthropic API key (get one at https://console.anthropic.com)

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY
   ```

5. **Run the backend**
   ```bash
   python main.py
   ```
   The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm start
   ```
   The app will open at `http://localhost:3000`

## Usage

### Creating a Design

1. Open the ClAuDe web app in your browser
2. Go to the "Design" tab
3. Describe your part in natural language:
   - "Create a cube with 100mm sides"
   - "Make a cylindrical pipe with 50mm inner diameter and 100mm height"
   - "Design a box with dimensions 200x150x100mm and a 20mm hole in the center"
4. Select design style (functional, aesthetic, minimal, complex)
5. Choose units (mm, cm, m, inches)
6. Click "Create Design"

### Using Generated Scripts

1. Once the script is generated, go to the "Script" tab
2. Review the FreeCAD Python code
3. Click "Download" to save the script
4. Open FreeCAD and go to: View → Panels → Python console
5. Copy-paste the entire script into the Python console
6. Press Enter to execute
7. Your design will appear in the 3D view!

### Chat Interface

1. Go to the "Chat" tab
2. Ask ClAuDe about CAD design:
   - "How do I create a fillet?"
   - "What's the best way to model this component?"
   - "Suggest improvements for my design"
3. ClAuDe provides helpful suggestions and explanations

## API Documentation

### Endpoints

#### POST `/api/design`
Generate a FreeCAD script from a description.

**Request:**
```json
{
  "description": "Create a cube with 100mm sides",
  "style": "functional",
  "units": "mm"
}
```

**Response:**
```json
{
  "design_id": "design_a1b2c3d4",
  "description": "Create a cube with 100mm sides",
  "parameters": {
    "shape_type": "box",
    "dimensions": {"length": 100, "width": 100, "height": 100},
    "position": {"x": 0, "y": 0, "z": 0},
    "rotation": {"x": 0, "y": 0, "z": 0},
    "material_type": "steel",
    "color": "gray",
    "style": "functional",
    "units": "mm"
  },
  "freecad_script": "#!/usr/bin/env python\n...",
  "status": "ready"
}
```

#### POST `/api/chat`
Chat with Claude about CAD design.

**Request:**
```json
{
  "content": "How do I create a hole in a box?",
  "role": "user"
}
```

**Response:**
```json
{
  "response": "To create a hole in a box in FreeCAD, you can...",
  "design_suggestions": []
}
```

#### GET `/api/health`
Check API health status.

**Response:**
```json
{
  "status": "healthy",
  "claude_api": "ready",
  "freecad_generator": "ready"
}
```

## Example Prompts

### Simple Shapes
- "Create a cube 100mm on each side"
- "Make a sphere with 75mm radius"
- "Design a cylinder 50mm radius and 200mm tall"

### Complex Objects
- "Create a box 200x150x100mm with a 20mm hole in the center"
- "Make a hollow cylinder with 80mm outer radius and 60mm inner radius"
- "Design a cone with 50mm base radius and 150mm height"

### Design Refinement
- "What would make this design stronger?"
- "How can I optimize this for 3D printing?"
- "Suggest a better approach for this component"

## Project Structure

```
ClAuDe/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration settings
│   ├── claude_handler.py        # Claude AI integration
│   ├── freecad_generator.py     # Script generation logic
│   ├── requirements.txt         # Python dependencies
│   └── .env.example             # Environment template
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── components/
│   │   │   ├── DesignForm.js
│   │   │   ├── ChatInterface.js
│   │   │   └── ScriptViewer.js
│   │   ├── store/
│   │   │   └── designStore.js
│   │   ├── styles/
│   │   │   ├── DesignForm.css
│   │   │   ├── ChatInterface.css
│   │   │   └── ScriptViewer.css
│   │   ├── App.js
│   │   ├── App.css
│   │   └── index.js
│   └── package.json
├── freecad_scripts/
│   ├── example_simple_cube.py
│   ├── example_cylinder.py
│   └── example_box_with_hole.py
├── docs/
│   ├── README.md
│   ├── API.md
│   └── INSTALLATION.md
└── .gitignore
```

## Supported Shapes

| Shape | Parameters | Example |
|-------|-----------|---------|
| **Cube/Box** | length, width, height | 100x100x100 box |
| **Cylinder** | radius, height | 50mm radius, 100mm height |
| **Sphere** | radius | 75mm radius sphere |
| **Cone** | radius, height | 50mm base radius, 150mm height |
| **Torus** | major_radius, minor_radius | Complex ring shapes |

## Advanced Features (Roadmap)

- [ ] Multi-part assemblies
- [ ] Automatic dimensioning
- [ ] Tolerance and fit specifications
- [ ] Material database integration
- [ ] CAM integration for manufacturing
- [ ] Real-time 3D preview
- [ ] Image/sketch import
- [ ] Solidworks integration
- [ ] Fusion 360 integration

## Troubleshooting

### API Key Error
- Make sure you have set `ANTHROPIC_API_KEY` in `.env`
- Verify your API key is valid at https://console.anthropic.com

### FreeCAD Script Won't Execute
- Ensure FreeCAD version 0.20 or newer is installed
- Check that the Python console is open (View → Panels → Python console)
- Copy the entire script and paste it into the console
- Press Enter to execute

### Frontend Won't Connect to Backend
- Verify the backend is running on `http://localhost:8000`
- Check CORS settings in `backend/config.py`
- Make sure no other process is using port 8000

### Script Generation Fails
- Check that the description is clear and specific
- Try breaking down complex designs into simpler components
- Review the API response for error messages

## Contributing

Contributions are welcome! Areas for improvement:
- Additional shape types
- Better parameter extraction
- CAD software integrations
- Performance optimization
- UI/UX enhancements

## License

MIT License - feel free to use and modify for your projects

## Support

For issues, questions, or suggestions:
- GitHub Issues: [Link to your repo]
- Email: support@claude-cad.local
- Documentation: Check the `/docs` folder

## Credits

- Built with [Claude AI](https://claude.ai)
- Frontend: [React](https://reactjs.org)
- Backend: [FastAPI](https://fastapi.tiangolo.com)
- 3D CAD: [FreeCAD](https://www.freecad.org)

---

**Happy Designing! 🚀**
