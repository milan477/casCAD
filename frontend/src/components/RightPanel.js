import React, { useEffect, useState } from 'react';
import { Send, Copy, Eye, EyeOff, Download, Layers } from 'lucide-react';
import Prism from 'prismjs';
import 'prismjs/themes/prism-dark.css';
import 'prismjs/components/prism-python';
import DecomposeModal from './DecomposeModal';
import '../styles/RightPanel.css';

export default function RightPanel({ messages, loading, onSendMessage }) {
  const [inputValue, setInputValue] = useState('');
  const [showCode, setShowCode] = useState(false);
  const [copiedId, setCopiedId] = useState(null);
  const [loadingModel, setLoadingModel] = useState(false);
  const [decomposeModal, setDecomposeModal] = useState(null);
  const [creatingAssembly, setCreatingAssembly] = useState(false);

  useEffect(() => {
    Prism.highlightAll();
  }, [messages]);

  const handleSend = () => {
    if (inputValue.trim()) {
      onSendMessage(inputValue);
      setInputValue('');
      setShowCode(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleCopyCode = (code, messageId) => {
    navigator.clipboard.writeText(code);
    setCopiedId(messageId);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const handleLoadModel = async (description) => {
    setLoadingModel(true);
    try {
      const response = await fetch('http://localhost:8000/api/export-stl', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          description: description,
        }),
      });

      const data = await response.json();

      if (data.success && data.stl_data) {
        // Load the STL in the viewer
        if (window.loadSTLInViewer) {
          window.loadSTLInViewer(data.stl_data, data.filename);
        }
      } else {
        alert('Failed to load model: ' + (data.message || 'Unknown error'));
      }
    } catch (error) {
      console.error('Error loading model:', error);
      alert('Error loading model: ' + error.message);
    } finally {
      setLoadingModel(false);
    }
  };

  const handleDecompose = async (description) => {
    try {
      console.log('[Decompose] Starting decomposition for:', description);
      const response = await fetch('http://localhost:8000/api/decompose', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          description: description,
        }),
      });

      console.log('[Decompose] Response status:', response.status);
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data = await response.json();
      console.log('[Decompose] Response data:', data);

      if (data.success) {
        setDecomposeModal(data.decomposition);
      } else {
        alert('Failed to decompose: ' + (data.error || 'Unknown error'));
      }
    } catch (error) {
      console.error('Error decomposing:', error);
      alert('Error: ' + error.message);
    }
  };

  const handleConfirmDecomposition = async (decomposition) => {
    setCreatingAssembly(true);
    try {
      console.log('[Assembly] Creating assembly with parts:', decomposition.parts);
      const response = await fetch('http://localhost:8000/api/create-assembly', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          parts: decomposition.parts,
        }),
      });

      console.log('[Assembly] Response status:', response.status);
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const data = await response.json();
      console.log('[Assembly] Response data:', data);

      if (data.success) {
        alert('Assembly created successfully!');
        setDecomposeModal(null);
      } else {
        alert('Failed to create assembly: ' + (data.error || 'Unknown error'));
      }
    } catch (error) {
      console.error('Error creating assembly:', error);
      alert('Error: ' + error.message);
    } finally {
      setCreatingAssembly(false);
    }
  };

  return (
    <div className="right-panel">
      {/* Chat Messages */}
      <div className="messages-container">
        {messages.length === 0 ? (
          <div className="empty-state">
            <p className="welcome-title">Welcome to ClAuDe</p>
            <p className="welcome-text">
              Describe what you'd like to create and I'll generate it for you
            </p>
          </div>
        ) : (
          messages.map((message) => (
            <div key={message.id} className={`message message-${message.type}`}>
              <div className="message-avatar">
                {message.type === 'user' ? '👤' : '🤖'}
              </div>
              <div className="message-content">
                <p className="message-text">{message.text}</p>

                {/* Code Viewer Toggle */}
                {message.python_code && (
                  <button
                    className="code-toggle"
                    onClick={() => setShowCode(!showCode)}
                  >
                    {showCode ? (
                      <>
                        <EyeOff size={16} />
                        Hide Code
                      </>
                    ) : (
                      <>
                        <Eye size={16} />
                        Show Code
                      </>
                    )}
                  </button>
                )}

                {/* Code Viewer */}
                {showCode && message.python_code && (
                  <div className="code-viewer">
                    <div className="code-header">
                      <span className="code-lang">Python</span>
                      <button
                        className={`copy-btn ${copiedId === message.id ? 'copied' : ''}`}
                        onClick={() => handleCopyCode(message.python_code, message.id)}
                      >
                        <Copy size={16} />
                        {copiedId === message.id ? 'Copied!' : 'Copy'}
                      </button>
                    </div>
                    <pre>
                      <code className="language-python">{message.python_code}</code>
                    </pre>
                  </div>
                )}

                {/* Load Model Button */}
                {message.python_code && message.execution_result?.success && (
                  <div className="action-buttons">
                    <button
                      className="load-model-btn"
                      onClick={() => handleLoadModel(message.text)}
                      disabled={loadingModel}
                    >
                      <Download size={16} />
                      {loadingModel ? 'Loading...' : 'View 3D Model'}
                    </button>

                    <button
                      className="decompose-btn"
                      onClick={() => handleDecompose(message.text)}
                    >
                      <Layers size={16} />
                      Create Assembly
                    </button>
                  </div>
                )}

                {/* Execution Status */}
                {message.execution_result && (
                  <div className="execution-status">
                    <div
                      className={`status-badge ${message.execution_result.success ? 'success' : 'error'}`}
                    >
                      {message.execution_result.success ? '✓ Success' : '✗ Error'}
                    </div>
                    {message.execution_result.message && (
                      <div className="status-message">
                        {message.execution_result.message}
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          ))
        )}

        {loading && (
          <div className="message message-assistant">
            <div className="message-avatar">🤖</div>
            <div className="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        )}
      </div>

      {/* Input Form */}
      <div className="input-form">
        <textarea
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Describe what you want to create..."
          disabled={loading}
          rows={3}
        />
        <button
          onClick={handleSend}
          disabled={!inputValue.trim() || loading}
          className="send-btn"
        >
          <Send size={20} />
        </button>
      </div>

      {/* Decompose Modal */}
      {decomposeModal && (
        <DecomposeModal
          decomposition={decomposeModal}
          onConfirm={handleConfirmDecomposition}
          onCancel={() => setDecomposeModal(null)}
        />
      )}
    </div>
  );
}
