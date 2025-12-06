import React, { useState, useEffect, useRef } from 'react';
import './App.css';

function App() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'assistant',
      text: "Hi! I'm ClAuDe, your CAD copilot. Tell me what you'd like to create in FreeCAD and I'll build it for you!",
      timestamp: new Date()
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    
    if (!inputValue.trim()) return;

    // Add user message
    const userMessage = {
      id: messages.length + 1,
      type: 'user',
      text: inputValue,
      timestamp: new Date()
    };
    
    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: inputValue
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to send message');
      }

      const data = await response.json();
      
      // Add AI response
      const assistantMessage = {
        id: messages.length + 2,
        type: 'assistant',
        text: data.response,
        python_code: data.python_code,
        execution_result: data.execution_result,
        timestamp: new Date()
      };
      
      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error:', error);
      const errorMessage = {
        id: messages.length + 2,
        type: 'assistant',
        text: `Error: ${error.message}`,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <header className="app-header">
        <h1>🚀 ClAuDe - CAD Copilot</h1>
        <p>Chat with AI to create FreeCAD designs</p>
      </header>

      <main className="chat-container">
        <div className="messages">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`message message-${message.type}`}
            >
              <div className="message-content">
                <p className="message-text">{message.text}</p>
                
                {message.execution_result && (
                  <div className={`execution-result ${message.execution_result.success ? 'success' : 'error'}`}>
                    <strong>Execution:</strong> {message.execution_result.message}
                    {message.execution_result.success && (
                      <span className="badge">✓ Design Created</span>
                    )}
                  </div>
                )}

                {message.python_code && (
                  <details className="code-block">
                    <summary>📝 View Generated Code</summary>
                    <pre><code>{message.python_code}</code></pre>
                  </details>
                )}
              </div>
              <span className="message-time">
                {message.timestamp.toLocaleTimeString()}
              </span>
            </div>
          ))}
          {loading && (
            <div className="message message-assistant loading">
              <div className="message-content">
                <p className="message-text">Thinking...</p>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form onSubmit={handleSendMessage} className="input-form">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Describe what you want to create..."
            disabled={loading}
            className="input-field"
          />
          <button
            type="submit"
            disabled={loading || !inputValue.trim()}
            className="send-button"
          >
            {loading ? '⏳' : '→'}
          </button>
        </form>
      </main>
    </div>
  );
}

export default App;
