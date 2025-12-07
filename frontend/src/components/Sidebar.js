import React from 'react';
import '../styles/Sidebar.css';

export default function Sidebar({ designs, onNewDesign, onSelectDesign, currentDesignId }) {
  return (
    <div className="sidebar">
      <div className="sidebar-header">
        <div className="sidebar-logo">
          <span className="sidebar-logo-emoji">🤖</span>
          <span className="sidebar-logo-text">ClAuDe</span>
        </div>
        <button className="new-design-btn" onClick={onNewDesign}>
          ➕ New
        </button>
      </div>

      <div className="designs-list">
        {designs.length === 0 ? (
          <div className="empty-designs">
            <p>No designs yet. Start by creating something new!</p>
          </div>
        ) : (
          designs.map((design) => (
            <button
              key={design.id}
              className={`design-item ${currentDesignId === design.id ? 'active' : ''}`}
              onClick={() => onSelectDesign(design)}
              title={design.name}
            >
              <div className="design-name">{design.name}</div>
              <div className="design-time">
                {new Date(design.timestamp).toLocaleDateString()}
              </div>
            </button>
          ))
        )}
      </div>
    </div>
  );
}
