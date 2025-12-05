# API Reference

## Base URL
```
http://localhost:8000
```

## Authentication
Currently, the API uses environment variable authentication via `ANTHROPIC_API_KEY`.

## Endpoints

### 1. Design Generation

#### POST `/api/design`
Generates a FreeCAD Python script from a natural language description.

**Request Body:**
```json
{
  "description": "Create a rectangular box with dimensions 200x150x100mm",
  "style": "functional",
  "units": "mm"
}
```

**Parameters:**
- `description` (string, required): Natural language description of the part
- `style` (string, optional): Design style - "functional", "aesthetic", "minimal", "complex" (default: "functional")
- `units` (string, optional): Units - "mm", "cm", "m", "inches" (default: "mm")

**Response (200 OK):**
```json
{
  "design_id": "design_a1b2c3d4",
  "description": "Create a rectangular box with dimensions 200x150x100mm",
  "parameters": {
    "id": "design_a1b2c3d4",
    "shape_type": "box",
    "dimensions": {
      "length": 200,
      "width": 150,
      "height": 100
    },
    "position": {
      "x": 0,
      "y": 0,
      "z": 0
    },
    "rotation": {
      "x": 0,
      "y": 0,
      "z": 0
    },
    "features": [],
    "material_type": "steel",
    "color": "gray",
    "description": "Create a rectangular box with dimensions 200x150x100mm",
    "style": "functional",
    "units": "mm"
  },
  "freecad_script": "#!/usr/bin/env python\n# -*- coding: utf-8 -*-\n...",
  "status": "ready"
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Error message describing what went wrong"
}
```

**Example Usage:**
```bash
curl -X POST "http://localhost:8000/api/design" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Create a cube 100mm on each side",
    "style": "functional",
    "units": "mm"
  }'
```

---

### 2. Chat Interface

#### POST `/api/chat`
Send a message to Claude for discussion about CAD design.

**Request Body:**
```json
{
  "content": "How do I create a hole in this box?",
  "role": "user"
}
```

**Parameters:**
- `content` (string, required): Your message to Claude
- `role` (string, optional): Role - "user" or "assistant" (default: "user")

**Response (200 OK):**
```json
{
  "response": "To create a hole in a box in FreeCAD, you can use several methods:\n\n1. **Boolean Subtraction**: Create the hole shape (cylinder) and subtract it from the box...",
  "design_suggestions": []
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Error processing your message"
}
```

**Example Usage:**
```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "What is the best way to create a rounded edge?",
    "role": "user"
  }'
```

---

### 3. Health Check

#### GET `/api/health`
Check the health status of the API and its components.

**Response (200 OK):**
```json
{
  "status": "healthy",
  "claude_api": "ready",
  "freecad_generator": "ready"
}
```

**Example Usage:**
```bash
curl http://localhost:8000/api/health
```

---

### 4. Root Endpoint

#### GET `/`
Basic health check and service information.

**Response (200 OK):**
```json
{
  "name": "ClAuDe - CAD Copilot API",
  "status": "running",
  "version": "1.0.0"
}
```

---

## Response Format

All responses follow this general format:

**Success (2xx):**
```json
{
  "data": "...",
  "status": "success"
}
```

**Error (4xx, 5xx):**
```json
{
  "detail": "Error description"
}
```

## Common Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Missing API key |
| 422 | Unprocessable Entity - Invalid data format |
| 500 | Internal Server Error |

## Shape Types Supported

| Type | Description | Parameters |
|------|-------------|-----------|
| `box` / `cube` | Rectangular box | length, width, height |
| `cylinder` | Cylindrical shape | radius, height |
| `sphere` | Spherical shape | radius |
| `cone` | Conical shape | radius, height |
| `torus` | Torus/ring shape | major_radius, minor_radius |

## Design Styles

| Style | Purpose |
|-------|---------|
| `functional` | Optimized for mechanical function |
| `aesthetic` | Optimized for visual appeal |
| `minimal` | Simplest geometry possible |
| `complex` | Includes advanced features |

## Unit Systems

| Unit | Description |
|------|-------------|
| `mm` | Millimeters (default) |
| `cm` | Centimeters |
| `m` | Meters |
| `inches` | Inches |

## Rate Limiting

Currently no rate limiting is implemented. In production, consider adding:
- Requests per minute per IP
- Requests per hour per user
- Concurrent request limits

## CORS

The API allows requests from origins specified in `.env` file:
```
CORS_ORIGINS=["http://localhost:3000"]
```

To add more origins, edit the `.env` file and restart the server.

## Error Handling

### API Errors

**Malformed request:**
```json
{
  "detail": "Invalid JSON in request body"
}
```

**Missing required parameter:**
```json
{
  "detail": "Field 'description' is required"
}
```

**Claude API error:**
```json
{
  "detail": "Error: API rate limit exceeded. Please try again later."
}
```

**FreeCAD script generation error:**
```json
{
  "detail": "Failed to generate FreeCAD script: Invalid parameters"
}
```

## Performance Considerations

- **Design generation**: ~2-5 seconds (depends on Claude API latency)
- **Chat responses**: ~1-3 seconds
- **Script execution in FreeCAD**: Varies by design complexity

## Integration Examples

### JavaScript/Fetch
```javascript
const response = await fetch('http://localhost:8000/api/design', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    description: 'Create a 100mm cube',
    style: 'functional',
    units: 'mm'
  })
});
const design = await response.json();
```

### Python/Requests
```python
import requests

response = requests.post(
    'http://localhost:8000/api/design',
    json={
        'description': 'Create a 100mm cube',
        'style': 'functional',
        'units': 'mm'
    }
)
design = response.json()
```

### cURL
```bash
curl -X POST http://localhost:8000/api/design \
  -H "Content-Type: application/json" \
  -d '{"description":"Create a 100mm cube","style":"functional","units":"mm"}'
```

## Future API Enhancements

- [ ] Image upload for sketch-to-CAD conversion
- [ ] Multi-part assembly generation
- [ ] Material and weight calculations
- [ ] Export to multiple formats (STEP, IGES, STL)
- [ ] Real-time preview endpoint
- [ ] Design history and versioning
- [ ] Collaborative design features
- [ ] Advanced parameter validation

---

For questions or issues, please refer to the main README.md or open an issue on GitHub.
