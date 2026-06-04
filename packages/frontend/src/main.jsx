import React from 'react'
import ReactDOM from 'react-dom/client'
import { Amplify } from 'aws-amplify'
import '@aws-amplify/ui-react/styles.css'
import { BrowserRouter } from 'react-router-dom'
import App from './App.jsx'

const { VITE_ApiGatewayURL } = import.meta.env;

Amplify.configure({
  API: {
    REST: {
      baseURI: {
        endpoint: VITE_ApiGatewayURL,
      }
    }
  }
});

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </React.StrictMode>,
);
