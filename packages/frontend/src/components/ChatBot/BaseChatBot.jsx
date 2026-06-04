import { useState, useEffect, useRef, useCallback } from 'react';
import { Button, TextAreaField, Loader } from '@aws-amplify/ui-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { postAPI } from '../../common/DataProvider';
import { v4 as uuid } from 'uuid';
import './BaseChatBot.css';

const markdownComponents = {
  a: ({ node: _n, ...props }) => (
    <a {...props} target="_blank" rel="noopener noreferrer" />
  ),
};

function getChatApiBaseUrl() {
  const u = import.meta.env.VITE_ApiGatewayURL;
  if (!u || typeof u !== 'string') {
    throw new Error('Falta VITE_ApiGatewayURL (URL base del servicio chatbot, ej. https://chatbot.../ )');
  }
  return u.replace(/\/$/, '');
}

function BaseChatBot({
  /** 'amplify': postAPI legacy. 'v1': POST /v1/chat + JSON como chat.html */
  apiMode = 'amplify',
  apiEndpoint,
  storageSessionKey = 'ohmycard-chat-session-id',
  showV1SessionControls = false,
  title = "Chat Assistant",
  initialMessage = null,
  contextData = null,
  contextPrompt = "",
  isVisible = false,
  onToggleVisibility,
  showButton = true,
  buttonText = "Chat Assistant",
  buttonIcon = null,
  placeholder = "Type your message...",
  sendButtonLabel = "Send",
  position = { bottom: "20px", right: "20px" }
}) {
  const [chatMessages, setChatMessages] = useState([]);
  const [userInput, setUserInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const [sessionId, setSessionId] = useState('');
  const chatContainerRef = useRef(null);

  // Sesión: v1 usa web-xxxx persistido (igual que chat.html); amplify usa uuid en sessionid
  useEffect(() => {
    if (apiMode === 'v1') {
      let sid = (localStorage.getItem(storageSessionKey) || '').trim();
      if (!sid) {
        sid = `web-${Math.random().toString(36).slice(2, 11)}`;
        localStorage.setItem(storageSessionKey, sid);
      }
      setSessionId(sid);
      return;
    }
    const newSessionId = uuid();
    setSessionId(newSessionId);
    localStorage.setItem('sessionid', newSessionId);
  }, [apiMode, storageSessionKey]);

  // Add initial welcome message if provided
  useEffect(() => {
    if (initialMessage && chatMessages.length === 0) {
      setChatMessages([
        {
          role: 'assistant',
          content: initialMessage
        }
      ]);
    }
  }, [initialMessage]);

  // Scroll to bottom of chat when messages change
  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop = chatContainerRef.current.scrollHeight;
    }
  }, [chatMessages]);

  const renderMessageContent = (content, role) => (
    <div className={`chat-message-md chat-message-md--${role}`}>
      <ReactMarkdown remarkPlugins={[remarkGfm]} components={markdownComponents}>
        {typeof content === 'string' ? content : String(content ?? '')}
      </ReactMarkdown>
    </div>
  );

  const startNewV1Session = useCallback(() => {
    const sid = `web-${Math.random().toString(36).slice(2, 11)}`;
    localStorage.setItem(storageSessionKey, sid);
    setSessionId(sid);
    if (initialMessage) {
      setChatMessages([{ role: 'assistant', content: initialMessage }]);
    } else {
      setChatMessages([]);
    }
  }, [initialMessage, storageSessionKey]);

  const loadV1History = useCallback(async () => {
    if (!sessionId.trim()) return;
    setChatLoading(true);
    try {
      const base = getChatApiBaseUrl();
      const res = await fetch(`${base}/v1/sessions/${encodeURIComponent(sessionId)}`);
      let data = {};
      try {
        data = await res.json();
      } catch {
        data = {};
      }
      if (!res.ok) {
        const detail = data.detail || data.message || res.statusText || `Error ${res.status}`;
        setChatMessages((prev) => [...prev, { role: 'assistant', content: `Error: ${detail}` }]);
        return;
      }
      const list = data.messages || [];
      setChatMessages(
        list.length > 0
          ? list.map((m) => ({ role: m.role, content: m.content }))
          : [{ role: 'assistant', content: '(Sin mensajes en esta sesión)' }]
      );
    } catch (err) {
      setChatMessages((prev) => [
        ...prev,
        { role: 'assistant', content: `Error: ${err?.message || String(err)}` },
      ]);
    } finally {
      setChatLoading(false);
    }
  }, [sessionId]);

  // Function to handle sending messages to the chatbot
  const handleSendMessage = async () => {
    if (!userInput.trim()) return;

    const newUserMessage = {
      role: 'user',
      content: userInput,
    };

    setChatMessages((prevMessages) => [...prevMessages, newUserMessage]);
    const outgoingText = userInput;
    setUserInput('');
    setChatLoading(true);

    try {
      let messageToSend = outgoingText;

      if (chatMessages.length === 0 && contextData && contextPrompt) {
        messageToSend = `${contextPrompt} ${JSON.stringify(contextData)}. Now, my first question is: ${outgoingText}`;
      }

      if (apiMode === 'v1') {
        const sid = sessionId.trim() || `web-${Math.random().toString(36).slice(2, 11)}`;
        if (!sessionId.trim()) {
          localStorage.setItem(storageSessionKey, sid);
          setSessionId(sid);
        }
        const base = getChatApiBaseUrl();
        const res = await fetch(`${base}/v1/chat`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ session_id: sid, message: messageToSend }),
        });
        let data = {};
        try {
          data = await res.json();
        } catch {
          data = {};
        }
        if (!res.ok) {
          const detail = data.detail || data.message || res.statusText || `Error ${res.status}`;
          setChatMessages((prev) => [...prev, { role: 'assistant', content: detail }]);
          return;
        }
        const reply = data.message ?? '';
        setChatMessages((prev) => [...prev, { role: 'assistant', content: reply }]);
        return;
      }

      if (!apiEndpoint) {
        throw new Error('apiEndpoint requerido cuando apiMode es amplify');
      }

      const response = await postAPI(apiEndpoint, messageToSend);

      if (response && response.bot) {
        setChatMessages((prevMessages) => [
          ...prevMessages,
          { role: 'assistant', content: response.bot },
        ]);
      } else {
        throw new Error('Invalid response from server');
      }
    } catch (err) {
      console.error('Error sending message:', err);
      const fallback =
        apiMode === 'v1'
          ? `Error de red: ${err?.message || 'desconocido'}`
          : 'Sorry, I encountered an error processing your request. Please try again.';
      setChatMessages((prevMessages) => [...prevMessages, { role: 'assistant', content: fallback }]);
    } finally {
      setChatLoading(false);
    }
  };

  const handleInputChange = (e) => setUserInput(e.target.value);

  // Handle Enter key press in the input field
  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <>
      {/* Chat Bot Button (optional) */}
      {showButton && !isVisible && (
        <div className="chat-bot-button-container" style={{ bottom: position.bottom, right: position.right }}>
          <Button 
            variation="primary" 
            size="large" 
            onClick={onToggleVisibility}
          >
            {buttonIcon || buttonText}
          </Button>
        </div>
      )}

      {/* Chat Bot Interface */}
      {isVisible && (
        <div className="chat-bot-container">
          {/* Chat Header */}
          <div className="chat-header">
            <div className="chat-header-main">
              <span className="chat-header-title">{title}</span>
              {apiMode === 'v1' && showV1SessionControls && (
                <div className="chat-header-v1-actions">
                  <Button
                    type="button"
                    variation="link"
                    size="small"
                    className="chat-header-session-button"
                    onClick={startNewV1Session}
                  >
                    Nueva sesión
                  </Button>
                </div>
              )}
            </div>
            <Button
              variation="link"
              size="small"
              onClick={onToggleVisibility}
              className="chat-header-close-button"
            >
              X
            </Button>
          </div>

          {/* Chat Messages */}
          <div ref={chatContainerRef} className="chat-messages-container">
            {chatMessages.length === 0 ? (
              <div className="chat-empty-message">
                Ask me anything!
              </div>
            ) : (
              chatMessages.map((msg, index) => (
                <div 
                  key={index} 
                  className={`chat-message ${msg.role === 'user' ? 'chat-message-user' : 'chat-message-assistant'}`}
                >
                  {renderMessageContent(msg.content, msg.role)}
                </div>
              ))
            )}
            {chatLoading && (
              <div className="chat-loading">
                <Loader size="small" />
              </div>
            )}
          </div>

          {/* Chat Input */}
          <div className="chat-input-container">
            <div className="chat-input-row">
              <div className="chat-input-field-container">
                <TextAreaField
                  label=""
                  labelHidden={true}
                  placeholder={placeholder}
                  value={userInput}
                  onChange={handleInputChange}
                  onKeyDown={handleKeyPress}
                  className="chat-input-field"
                  rows={2}
                  autoFocus
                />
              </div>
            </div>
            <Button 
              variation="primary" 
              onClick={handleSendMessage}
              isDisabled={!userInput.trim() || chatLoading}
              className="chat-send-button"
            >
              {sendButtonLabel}
            </Button>
          </div>
        </div>
      )}
    </>
  );
}

export default BaseChatBot;
