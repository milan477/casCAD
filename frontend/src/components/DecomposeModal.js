import React, { useState } from 'react';
import { X, Plus, Trash2, ChevronDown, ChevronUp } from 'lucide-react';
import '../styles/DecomposeModal.css';

export default function DecomposeModal({ decomposition, onConfirm, onCancel }) {
  const [parts, setParts] = useState(decomposition.parts || []);
  const [editingId, setEditingId] = useState(null);
  const [expandedId, setExpandedId] = useState(null);
  const [newPart, setNewPart] = useState(null);

  const handleUpdatePart = (id, field, value) => {
    setParts(parts.map(p => 
      p.id === id ? { ...p, [field]: value } : p
    ));
  };

  const handleAddPart = () => {
    if (newPart && newPart.name) {
      const part = {
        id: `part_${Date.now()}`,
        name: newPart.name,
        description: newPart.description || '',
        complexity: newPart.complexity || 'medium',
        notes: newPart.notes || ''
      };
      setParts([...parts, part]);
      setNewPart(null);
    }
  };

  const handleRemovePart = (id) => {
    setParts(parts.filter(p => p.id !== id));
  };

  const handleConfirm = () => {
    onConfirm({
      ...decomposition,
      parts: parts
    });
  };

  return (
    <div className="decompose-modal-overlay">
      <div className="decompose-modal">
        <div className="modal-header">
          <h2>Assembly Decomposition</h2>
          <button onClick={onCancel} className="close-btn">
            <X size={24} />
          </button>
        </div>

        <div className="modal-content">
          <div className="project-info">
            <h3>{decomposition.project_name}</h3>
            <p>{decomposition.description}</p>
          </div>

          <div className="parts-section">
            <h3 className="section-title">Parts to Create ({parts.length})</h3>
            
            <div className="parts-list">
              {parts.map((part) => (
                <div key={part.id} className="part-item">
                  <div 
                    className="part-header"
                    onClick={() => setExpandedId(expandedId === part.id ? null : part.id)}
                  >
                    <div className="part-title">
                      <button className="expand-btn">
                        {expandedId === part.id ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
                      </button>
                      <span className="part-name">{part.name}</span>
                      <span className="complexity-badge">{part.complexity}</span>
                    </div>
                    <button 
                      onClick={(e) => {
                        e.stopPropagation();
                        handleRemovePart(part.id);
                      }}
                      className="remove-btn"
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>

                  {expandedId === part.id && (
                    <div className="part-details">
                      <div className="detail-group">
                        <label>Name</label>
                        <input
                          type="text"
                          value={part.name}
                          onChange={(e) => handleUpdatePart(part.id, 'name', e.target.value)}
                        />
                      </div>

                      <div className="detail-group">
                        <label>Description</label>
                        <textarea
                          value={part.description}
                          onChange={(e) => handleUpdatePart(part.id, 'description', e.target.value)}
                          rows={3}
                        />
                      </div>

                      <div className="detail-group">
                        <label>Complexity</label>
                        <select
                          value={part.complexity}
                          onChange={(e) => handleUpdatePart(part.id, 'complexity', e.target.value)}
                        >
                          <option value="simple">Simple</option>
                          <option value="medium">Medium</option>
                          <option value="complex">Complex</option>
                        </select>
                      </div>

                      <div className="detail-group">
                        <label>Notes</label>
                        <textarea
                          value={part.notes}
                          onChange={(e) => handleUpdatePart(part.id, 'notes', e.target.value)}
                          rows={2}
                        />
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>

            {/* Add New Part */}
            <button 
              onClick={() => setNewPart(newPart ? null : {})}
              className="add-part-btn"
            >
              <Plus size={18} />
              Add Part
            </button>

            {newPart !== null && (
              <div className="new-part-form">
                <div className="detail-group">
                  <label>Part Name</label>
                  <input
                    type="text"
                    placeholder="e.g., Front Leg"
                    value={newPart.name || ''}
                    onChange={(e) => setNewPart({ ...newPart, name: e.target.value })}
                  />
                </div>

                <div className="detail-group">
                  <label>Description</label>
                  <textarea
                    placeholder="e.g., Square wooden leg 40x40x800mm"
                    value={newPart.description || ''}
                    onChange={(e) => setNewPart({ ...newPart, description: e.target.value })}
                    rows={2}
                  />
                </div>

                <div className="detail-group">
                  <label>Complexity</label>
                  <select
                    value={newPart.complexity || 'medium'}
                    onChange={(e) => setNewPart({ ...newPart, complexity: e.target.value })}
                  >
                    <option value="simple">Simple</option>
                    <option value="medium">Medium</option>
                    <option value="complex">Complex</option>
                  </select>
                </div>

                <div className="form-actions">
                  <button 
                    onClick={handleAddPart}
                    className="confirm-btn"
                  >
                    Add Part
                  </button>
                  <button 
                    onClick={() => setNewPart(null)}
                    className="cancel-btn"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>

        <div className="modal-footer">
          <button onClick={onCancel} className="cancel-btn">
            Cancel
          </button>
          <button onClick={handleConfirm} className="confirm-btn">
            Create Assembly ({parts.length} parts)
          </button>
        </div>
      </div>
    </div>
  );
}
