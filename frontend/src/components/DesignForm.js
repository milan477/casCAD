import React, { useState } from 'react';
import { Send, Loader } from 'lucide-react';
import '../styles/DesignForm.css';

function DesignForm({ onSubmit, loading }) {
  const [description, setDescription] = useState('');
  const [style, setStyle] = useState('functional');
  const [units, setUnits] = useState('mm');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (description.trim()) {
      onSubmit(description, style, units);
    }
  };

  const examples = [
    { title: 'Simple Cube', desc: 'Create a cube with 100mm sides' },
    { title: 'Cylinder', desc: 'Create a cylinder with 50mm radius and 200mm height' },
    { title: 'Sphere', desc: 'Create a sphere with 75mm radius' },
    { title: 'Box with Hole', desc: 'Create a 200x150x100mm box with a 20mm hole in the center' },
  ];

  return (
    <div className="design-form">
      <h2>Create a Design</h2>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="description">Design Description</label>
          <textarea
            id="description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Describe the part you want to create... e.g., 'A rectangular box 100mm x 50mm x 30mm with rounded corners'"
            disabled={loading}
            rows={5}
          />
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="style">Design Style</label>
            <select
              id="style"
              value={style}
              onChange={(e) => setStyle(e.target.value)}
              disabled={loading}
            >
              <option value="functional">Functional</option>
              <option value="aesthetic">Aesthetic</option>
              <option value="minimal">Minimal</option>
              <option value="complex">Complex</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="units">Units</label>
            <select
              id="units"
              value={units}
              onChange={(e) => setUnits(e.target.value)}
              disabled={loading}
            >
              <option value="mm">Millimeters (mm)</option>
              <option value="cm">Centimeters (cm)</option>
              <option value="m">Meters (m)</option>
              <option value="inches">Inches (in)</option>
            </select>
          </div>
        </div>

        <button type="submit" disabled={loading || !description.trim()} className="btn-primary">
          {loading ? (
            <>
              <Loader size={18} className="spinner" />
              Creating Design...
            </>
          ) : (
            <>
              <Send size={18} />
              Create Design
            </>
          )}
        </button>
      </form>

      <div className="examples">
        <h3>Example Prompts</h3>
        <div className="examples-grid">
          {examples.map((example, idx) => (
            <button
              key={idx}
              className="example-card"
              onClick={() => setDescription(example.desc)}
              disabled={loading}
            >
              <strong>{example.title}</strong>
              <p>{example.desc}</p>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

export default DesignForm;
