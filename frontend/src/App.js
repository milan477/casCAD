import React, { useState, useCallback } from 'react';
import Sidebar from './components/Sidebar';
import ChatInterface from './components/ChatInterface';
import './styles/Global.css';
import './styles/App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [designs, setDesigns] = useState([]);
  const [currentDesignId, setCurrentDesignId] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSendMessage = useCallback(async (messageText) => {
    // Add user message
    const userMessage = {
      id: Date.now(),
      type: 'user',
      text: messageText,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: messageText,
        }),
      });

      const data = await response.json();

      // Add assistant message with response
      const assistantMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        text: data.response || 'Design created successfully',
        timestamp: new Date(),
        python_code: data.python_code,
        execution_result: data.execution_result,
      };

      setMessages((prev) => [...prev, assistantMessage]);

      // Add to designs history if successful
      if (data.execution_result?.success) {
        const newDesign = {
          id: Date.now(),
          name: messageText.substring(0, 50),
          timestamp: new Date(),
          code: data.python_code,
          response: data.response,
          userMessage: messageText,
        };
        setDesigns((prev) => [newDesign, ...prev]);
        setCurrentDesignId(newDesign.id);
      }
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        id: Date.now() + 2,
        type: 'assistant',
        text: `Sorry, there was an error: ${error.message}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleNewDesign = () => {
    setMessages([]);
    setCurrentDesignId(null);
  };

  const handleSelectDesign = (design) => {
    setCurrentDesignId(design.id);
    setMessages([
      {
        id: design.id,
        type: 'user',
        text: design.userMessage,
        timestamp: design.timestamp,
      },
      {
        id: design.id + 1,
        type: 'assistant',
        text: design.response,
        timestamp: design.timestamp,
        python_code: design.code,
      },
    ]);
  };

  return (
    <div className="app">
      <Sidebar
        designs={designs}
        onNewDesign={handleNewDesign}
        onSelectDesign={handleSelectDesign}
        currentDesignId={currentDesignId}
      />
      <ChatInterface
        messages={messages}
        loading={loading}
        onSendMessage={handleSendMessage}
      />
    </div>
  );
}

export default App;
