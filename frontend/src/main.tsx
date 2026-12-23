import React from 'react'
import ReactDOM from 'react-dom/client'
import { HashRouter } from 'react-router-dom'
import App from './App'
import { SeasonProvider } from './context/SeasonContext'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <HashRouter>
      <SeasonProvider>
        <App />
      </SeasonProvider>
    </HashRouter>
  </React.StrictMode>,
)
