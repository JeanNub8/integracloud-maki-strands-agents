import { ThemeProvider } from '@aws-amplify/ui-react';
import { Routes, Route } from 'react-router-dom';
import Navbar from './components/navbar';
import AgentChatBot from './components/ChatBot/AgentChatBot';
import background from './assets/background.png';
import { useEffect } from 'react';

function App() {
  // Apply styles to html and body elements to prevent shifting
  useEffect(() => {
    // Save original styles to restore them later
    const originalBodyStyle = document.body.style.cssText;
    const originalHtmlStyle = document.documentElement.style.cssText;
    
    // Apply styles to prevent background shifting
    document.body.style.margin = '0';
    document.body.style.padding = '0';
    document.body.style.overflow = 'auto';
    document.body.style.height = '100%';
    document.documentElement.style.height = '100%';
    document.documentElement.style.overflow = 'hidden'; // Prevent overscroll
    
    // Cleanup function to restore original styles when component unmounts
    return () => {
      document.body.style.cssText = originalBodyStyle;
      document.documentElement.style.cssText = originalHtmlStyle;
    };
  }, []);

  return (
    <ThemeProvider>
      <div style={{ 
        minHeight: '100vh',
        margin: '0', 
        padding: '1em 1em 2em 1em', // Added more padding at bottom
        backgroundImage: `url(${background})`, 
        backgroundSize: 'cover',
        backgroundAttachment: 'fixed',
        backgroundPosition: 'center center',
        position: 'relative',
        boxSizing: 'border-box',
        overflowX: 'hidden' // Prevent horizontal scrolling
      }}>
        <Navbar />
        
        <Routes>
          <Route path="/" element={<AgentChatBot />} />
        </Routes>
      </div>
    </ThemeProvider>
  );
}

export default App;