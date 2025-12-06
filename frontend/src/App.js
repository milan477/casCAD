import React, { useState, useCallback } from 'react';
import Sidebar from './components/Sidebar';
import MainViewer from './components/MainViewer';
import RightPanel from './components/RightPanel';
import './styles/Global.css';
import './styles/App.css';

function App() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'assistant',
      text: "Hi! I'm ClAuDe, your AI-powered CAD Copilot. Describe what you'd like to create and I'll generate it in FreeCAD for you.",
      timestamp: new Date(),
    },
  ]);

  const [designs, setDesigns] = useState([]);
  const [currentDesignId, setCurrentDesignId] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSendMessage = useCallback(async (messageText) => {
    // Add user message
    const userMessage = {
      id: messages.length + 1,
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
        id: messages.length + 2,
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
        };
        setDesigns((prev) => [newDesign, ...prev]);
        setCurrentDesignId(newDesign.id);
      }
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        id: messages.length + 2,
        type: 'assistant',
        text: `Sorry, there was an error: ${error.message}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  }, [messages.length]);

  const handleNewDesign = () => {
    setMessages([
      {
        id: 1,
        type: 'assistant',
        text: "Hi! I'm ClAuDe, your AI-powered CAD Copilot. Describe what you'd like to create and I'll generate it in FreeCAD for you.",
        timestamp: new Date(),
      },
    ]);
    setCurrentDesignId(null);
  };

  const handleSelectDesign = (design) => {
    setCurrentDesignId(design.id);
    setMessages([
      {
        id: 1,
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
      <MainViewer isLoading={loading} />
      <RightPanel
        messages={messages}
        loading={loading}
        onSendMessage={handleSendMessage}
      />
    </div>
  );
}

export default App;
