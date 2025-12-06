import React, { useState } from 'react';
import { Plus, Settings, ChevronDown, ChevronUp } from 'lucide-react';
import '../styles/Sidebar.css';

export default function Sidebar({ designs, onNewDesign, onSelectDesign, currentDesignId }) {
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isHistoryOpen, setIsHistoryOpen] = useState(true);

  return (
    <div className="sidebar">
      {/* Logo */}
      <div className="sidebar-logo">
        <span className="logo-emoji">🤖</span>
        <span className="logo-text">ClAuDe</span>
      </div>

      {/* New Design Button */}
      <button className="new-design-btn" onClick={onNewDesign}>
        <Plus size={20} />
        <span>New Design</span>
      </button>

      {/* Design History */}
      <div className="sidebar-section">
        <button
          className="section-header"
          onClick={() => setIsHistoryOpen(!isHistoryOpen)}
        >
          <span>Recent Designs</span>
          {isHistoryOpen ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
        </button>

        {isHistoryOpen && (
          <div className="designs-list">
            {designs.length === 0 ? (
              <p className="empty-state">No designs yet</p>
            ) : (
              designs.map((design) => (
                <button
                  key={design.id}
                  className={`design-item ${currentDesignId === design.id ? 'active' : ''}`}
                  onClick={() => onSelectDesign(design)}
                  title={design.name}
                >
                  <span className="design-name">{design.name}</span>
                  <span className="design-time">
                    {new Date(design.timestamp).toLocaleDateString()}
                  </span>
                </button>
              ))
            )}
          </div>
        )}
      </div>

      {/* Settings */}
      <div className="sidebar-section settings-section">
        <button
          className="section-header"
          onClick={() => setIsSettingsOpen(!isSettingsOpen)}
        >
          <Settings size={18} />
          <span>Settings</span>
          {isSettingsOpen ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
        </button>

        {isSettingsOpen && (
          <div className="settings-content">
            <div className="setting-item">
              <span>FreeCAD Status</span>
              <span className="status-badge online">● Online</span>
            </div>
            <div className="setting-item">
              <span>Theme</span>
              <button className="theme-toggle">Dark</button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
