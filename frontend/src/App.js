import React, { useState } from 'react';
import { Send, Loader, CheckCircle, AlertCircle } from 'lucide-react';
import './App.css';
import DesignForm from './components/DesignForm';
import ChatInterface from './components/ChatInterface';
import ScriptViewer from './components/ScriptViewer';
import useDesignStore from './store/designStore';

function App() {
  const [activeTab, setActiveTab] = useState('design'); // 'design', 'chat', 'script'
  const [loading, setLoading] = useState(false);
  const { currentDesign, addDesign } = useDesignStore();

  const handleDesignSubmit = async (description, style, units) => {
    setLoading(true);
    try {
      const response = await fetch('/api/design', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          description,
          style,
          units,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to create design');
      }

      const data = await response.json();
      addDesign(data);
      setActiveTab('script');
    } catch (error) {
      console.error('Error:', error);
      alert('Error creating design. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>🚀 ClAuDe - CAD Copilot</h1>
        <p>AI-powered design assistant for FreeCAD</p>
      </header>

      <div className="app-container">
        <nav className="tabs">
          <button
            className={`tab ${activeTab === 'design' ? 'active' : ''}`}
            onClick={() => setActiveTab('design')}
          >
            Design
          </button>
          <button
            className={`tab ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
          >
            Chat
          </button>
          <button
            className={`tab ${activeTab === 'script' ? 'active' : ''}`}
            onClick={() => setActiveTab('script')}
          >
            Script
          </button>
        </nav>

        <div className="content">
          {activeTab === 'design' && (
            <div className="tab-content">
              <DesignForm onSubmit={handleDesignSubmit} loading={loading} />
            </div>
          )}

          {activeTab === 'chat' && (
            <div className="tab-content">
              <ChatInterface />
            </div>
          )}

          {activeTab === 'script' && (
            <div className="tab-content">
              {currentDesign ? (
                <ScriptViewer design={currentDesign} />
              ) : (
                <div className="empty-state">
                  <AlertCircle size={48} />
                  <p>No design created yet. Create a design first!</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      <footer className="app-footer">
        <p>ClAuDe © 2024 | Powered by Claude AI + FreeCAD</p>
      </footer>
    </div>
  );
}

export default App;
