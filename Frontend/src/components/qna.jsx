import React, { useState } from 'react'
import styles from './qna.module.css'
import axios from "axios"

function Qna() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = input.trim();
    
    // Add user message to UI
    const newUserMessage = { text: userMessage, sender: 'user' };
    setMessages(prev => [...prev, newUserMessage]);
    setInput('');
    setLoading(true);

    try {
      // Send request to backend
      const response = await axios.post("http://127.0.0.1:8000/chatbot", {
        question: userMessage,
        name:localStorage.getItem('user_name'),
        password:localStorage.getItem('user_password')
      });

      const botResponse = response.data.response; // Adjust based on your API response structure
      
      // Add bot response to UI
      setMessages(prev => [...prev, { text: botResponse, sender: 'bot' }]);
      
    } catch (error) {
      console.error("Error:", error);
      
      // Show error message to user
      setMessages(prev => [...prev, { 
        text: "Sorry, I encountered an error. Please try again.", 
        sender: 'bot'
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h3>How can I help you today?</h3>
      </div>
      
      <div className={styles.output}>
        {messages.length === 0 ? (
          <div className={styles.emptyState}>
            <p>Start a conversation by asking a question below</p>
          </div>
        ) : (
          messages.map((msg, index) => (
            <div 
              key={index} 
              className={msg.sender === 'user' ? styles.userMessage : styles.botMessage}
            >
              <div className={styles.messageContent}>
                {msg.text}
              </div>
            </div>
          ))
        )}
        
        {loading && (
          <div className={styles.botMessage}>
            <div className={styles.messageContent}>
              Thinking...
            </div>
          </div>
        )}
      </div>

      <div className={styles.inputArea}>
        <textarea 
          className={styles.question}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          placeholder='Write your question here...'
          rows="3"
          disabled={loading}
        />
        <button 
          className={styles.sendButton} 
          onClick={handleSend}
          disabled={loading}
        >
          {loading ? 'Sending...' : 'Send'}
        </button>
      </div>
    </div>
  )
}

export default Qna