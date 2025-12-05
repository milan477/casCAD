import React, { useState } from 'react';
import { Copy, Download, CheckCircle } from 'lucide-react';
import '../styles/ScriptViewer.css';

function ScriptViewer({ design }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(design.freecad_script);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownload = () => {
    const element = document.createElement('a');
    const file = new Blob([design.freecad_script], { type: 'text/plain' });
    element.href = URL.createObjectURL(file);
    element.download = `${design.design_id}_design.py`;
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  return (
    <div className="script-viewer">
      <div className="script-header">
        <div>
          <h2>{design.description}</h2>
          <div className="design-meta">
            <span className="badge">{design.parameters.shape_type}</span>
            <span className="badge">{design.parameters.style}</span>
            <span className="badge">{design.parameters.units}</span>
          </div>
        </div>
        <div className="script-actions">
          <button onClick={handleCopy} className="btn-icon">
            {copied ? <CheckCircle size={20} /> : <Copy size={20} />}
            {copied ? 'Copied!' : 'Copy'}
          </button>
          <button onClick={handleDownload} className="btn-icon">
            <Download size={20} />
            Download
          </button>
        </div>
      </div>

      <div className="script-parameters">
        <h3>Design Parameters</h3>
        <div className="parameters-grid">
          <div className="param">
            <strong>Shape Type:</strong>
            <span>{design.parameters.shape_type}</span>
          </div>
          <div className="param">
            <strong>Dimensions:</strong>
            <span>
              {Object.entries(design.parameters.dimensions)
                .map(([key, val]) => `${key}: ${val}`)
                .join(', ')}
            </span>
          </div>
          <div className="param">
            <strong>Position:</strong>
            <span>
              X: {design.parameters.position.x}, Y: {design.parameters.position.y}, Z:{' '}
              {design.parameters.position.z}
            </span>
          </div>
          <div className="param">
            <strong>Material:</strong>
            <span>{design.parameters.material_type}</span>
          </div>
        </div>
      </div>

      <div className="script-code">
        <h3>FreeCAD Python Script</h3>
        <pre>
          <code>{design.freecad_script}</code>
        </pre>
      </div>

      <div className="script-instructions">
        <h3>How to use this script:</h3>
        <ol>
          <li>Open FreeCAD</li>
          <li>Create a new document (File → New)</li>
          <li>Open the Python console (View → Panels → Python console)</li>
          <li>Copy the script above and paste it into the Python console</li>
          <li>Press Enter to execute</li>
          <li>Your design will appear in the 3D view!</li>
        </ol>
      </div>
    </div>
  );
}

export default ScriptViewer;
