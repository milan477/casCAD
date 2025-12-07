import React, { useState, useRef, useEffect } from 'react';
import '../styles/ChatInterface.css';

function ChatInterface({ messages, loading, onSendMessage }) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !loading) {
      onSendMessage(input);
      setInput('');
    }
  };

  return (
    <div className="chat-interface">
      <div className="chat-header">
        <h1>ClAuDe</h1>
        <p>AI-Powered CAD Design Assistant</p>
      </div>

      <div className="chat-messages">
        {messages.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">🎨</div>
            <h2>What would you like to create?</h2>
            <p>Describe your design in natural language and I'll generate it in FreeCAD for you.</p>
            <div className="example-prompts">
              <button onClick={() => onSendMessage('Create a cube 50x50x50')}>
                Create a cube
              </button>
              <button onClick={() => onSendMessage('Create a table with 4 legs')}>
                Table with legs
              </button>
              <button onClick={() => onSendMessage('Create a cylinder radius 30 height 100')}>
                Create a cylinder
              </button>
            </div>
          </div>
        ) : (
          <>
            {messages.map((msg) => (
              <div key={msg.id} className={`message message-${msg.type}`}>
                <div className="message-avatar">
                  {msg.type === 'user' ? '👤' : '🤖'}
                </div>
                <div className="message-content">
                  <div className="message-text">{msg.text}</div>
                  {msg.execution_result && (
                    <div
                      className={`execution-status ${
                        msg.execution_result.success ? 'success' : 'error'
                      }`}
                    >
                      {msg.execution_result.success ? '✓' : '✗'} {msg.execution_result.message}
                    </div>
                  )}
                  {msg.python_code && (
                    <details className="code-block">
                      <summary>View Python Code</summary>
                      <pre>
                        <code>{msg.python_code}</code>
                      </pre>
                    </details>
                  )}
                </div>
              </div>
            ))}
            {loading && (
              <div className="message message-assistant">
                <div className="message-avatar">🤖</div>
                <div className="message-content">
                  <div className="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>

      <form className="chat-input-form" onSubmit={handleSubmit}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Describe your design..."
          disabled={loading}
          autoFocus
        />
        <button type="submit" disabled={loading || !input.trim()}>
          {loading ? '⏳' : '➤'}
        </button>
      </form>
    </div>
  );
}

export default ChatInterface;
