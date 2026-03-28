// frontend/src/App.jsx
/**
 * Finance RAG POC - React Frontend
 * Main chat interface for financial Q&A
 */

import React, { useState, useRef, useEffect } from 'react';
import './App.css';

export default function ChatApp() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: '👋 Welcome to Finance RAG! Ask me about stocks, companies, economic indicators, and financial news. I search through public financial data and news sources.',
      sources: []
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState(null);
  const [activeTab, setActiveTab] = useState('chat'); // 'chat' or 'sources'
  const messagesEnd = useRef(null);

  // Check backend status on mount
  useEffect(() => {
    checkStatus();
    const statusInterval = setInterval(checkStatus, 10000); // Check every 10s
    return () => clearInterval(statusInterval);
  }, []);

  const checkStatus = async () => {
    try {
      const response = await fetch('http://localhost:8000/status');
      const data = await response.json();
      setStatus(data);
    } catch (error) {
      setStatus({
        status: 'error',
        message: 'Backend not running. Start it with: python -m uvicorn backend.app:app --reload'
      });
    }
  };

  const scrollToBottom = () => {
    messagesEnd.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMsg = { role: 'user', text: input };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:8000/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          query: input,
          // Optional filters can be added here
          ticker_filter: null,
          doc_type_filter: null,
          date_range: null
        })
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();

      setMessages(prev => [...prev, {
        role: 'assistant',
        text: data.answer,
        sources: data.sources,
        metadata: {
          chunks_retrieved: data.chunks_retrieved,
          retrieval_time: data.retrieval_time,
          generation_time: data.generation_time
        }
      }]);
    } catch (error) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        text: `❌ Error: ${error.message}\n\nMake sure the backend is running on http://localhost:8000`
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="app-container">
      {/* Header */}
      <header className="app-header">
        <div className="header-content">
          <h1>📊 Finance RAG</h1>
          <p>Retrieval-augmented generation for financial analysis</p>
        </div>
        <div className="header-status">
          {status ? (
            <>
              <div className={`status-badge ${status.ready ? 'ready' : 'loading'}`}>
                {status.ready ? '✓ Ready' : '⏳ Loading'}
              </div>
              <div className="status-text">
                {status.documents} docs • {status.chunks} chunks
              </div>
            </>
          ) : (
            <div className="status-badge loading">🔄 Checking...</div>
          )}
        </div>
      </header>

      {/* Main Content */}
      <div className="app-content">
        {/* Messages */}
        <div className="messages-container">
          {messages.map((msg, idx) => (
            <div key={idx} className={`message-group ${msg.role}`}>
              <div className={`message ${msg.role}`}>
                <div className="message-text">{msg.text}</div>
              </div>

              {/* Sources Panel */}
              {msg.sources && msg.sources.length > 0 && (
                <div className="sources-panel">
                  <div className="sources-header">📄 Sources</div>
                  {msg.sources.map((src, i) => (
                    <div key={i} className="source-item">
                      <div className="source-ticker">{src.ticker}</div>
                      <div className="source-details">
                        <div className="source-title">{src.title}</div>
                        <div className="source-meta">
                          {src.source} • {src.date}
                        </div>
                      </div>
                      <div className="source-score">
                        {(src.relevance_score * 100).toFixed(0)}%
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* Metadata */}
              {msg.metadata && (
                <div className="message-metadata">
                  ⏱️ Retrieved: {msg.metadata.retrieval_time}s | Generated: {msg.metadata.generation_time}s
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div className="message-group assistant">
              <div className="message assistant loading">
                <div className="typing-indicator">
                  <span></span><span></span><span></span>
                </div>
                <div className="loading-text">Analyzing financial data...</div>
              </div>
            </div>
          )}

          <div ref={messagesEnd} />
        </div>
      </div>

      {/* Input Area */}
      <div className="input-area">
        <div className="input-wrapper">
          <textarea
            className="message-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask about companies, stocks, economic data, or financial trends..."
            disabled={loading || !status?.ready}
            rows="3"
          />
          <button
            className="send-button"
            onClick={sendMessage}
            disabled={loading || !status?.ready || !input.trim()}
          >
            {loading ? '⏳' : '➤'} Send
          </button>
        </div>

        <div className="input-footer">
          <div className="example-queries">
            <span className="label">Try asking:</span>
            <button
              className="example-btn"
              onClick={() => setInput("What's Apple's revenue trend over the last 3 years?")}
              disabled={loading}
            >
              Apple Revenue
            </button>
            <button
              className="example-btn"
              onClick={() => setInput("How does Tesla's profitability compare to Ford?")}
              disabled={loading}
            >
              Tesla vs Ford
            </button>
            <button
              className="example-btn"
              onClick={() => setInput("What's the Fed's current stance on interest rates?")}
              disabled={loading}
            >
              Fed Policy
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
