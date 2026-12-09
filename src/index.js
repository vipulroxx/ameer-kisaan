import React from 'react';
import ReactDOM from 'react-dom/client';
import '@fontsource/noto-sans/latin-400.css';
import '@fontsource/noto-sans/latin-700.css';
import '@fontsource/noto-sans/devanagari-400.css';
import '@fontsource/noto-sans/devanagari-700.css';
import './index.css';
import './chartSetup';
import App from './App';
import reportWebVitals from './reportWebVitals';
import * as serviceWorkerRegistration from './serviceWorkerRegistration'; // Change to this import
import { BrowserRouter } from 'react-router-dom';

const root = ReactDOM.createRoot(document.getElementById('root'));

root.render(
  <React.StrictMode>
    {/* basename lets the app run under a sub-path, e.g. GitHub Pages' /ameer-kisaan */}
    <BrowserRouter basename={process.env.PUBLIC_URL}>
      <App />
    </BrowserRouter>
  </React.StrictMode>
);

// The build ships no service worker (there is no src/service-worker.js), so
// registering one only fails. Unregister instead, which also removes any
// worker an older deploy left behind in a visitor's browser.
serviceWorkerRegistration.unregister();

reportWebVitals();
