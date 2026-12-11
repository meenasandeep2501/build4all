// App.jsx — Root component. Sets up routing between 3 pages.
// File: frontend/src/App.jsx  (replace the Vite-generated one)

import React from 'react'
import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom'
import Dashboard from './pages/Dashboard'  // → src/pages/Dashboard.jsx
import Events    from './pages/Events'     // → src/pages/Events.jsx
import Files     from './pages/Files'      // → src/pages/Files.jsx

function App() {
  return (
    <BrowserRouter>
      <div style={{minHeight:'100vh', background:'#0a0e1a', color:'#e2e8f0'}}>

        {/* Navigation bar */}
        <nav style={{background:'#0f1526', borderBottom:'1px solid #1e2a4a',
                     padding:'0 24px', display:'flex', alignItems:'center', gap:'24px', height:'52px'}}>
          <span style={{fontWeight:'800', fontSize:'16px', color:'#93c5fd'}}>🛡 SentinelWatch</span>
          {[
            {to:'/',        label:'Dashboard'},
            {to:'/events',  label:'Events'},
            {to:'/files',   label:'Files'}
          ].map(({to, label}) => (
            <NavLink key={to} to={to} end style={({isActive}) => ({
              color: isActive ? '#3b82f6' : '#64748b',
              fontWeight: isActive ? '700' : '500',
              fontSize: '14px', textDecoration: 'none'
            })}>{label}</NavLink>
          ))}
        </nav>

        {/* Page content */}
        <Routes>
          <Route path="/"        element={<Dashboard />} />
          <Route path="/events"  element={<Events />}    />
          <Route path="/files"   element={<Files />}     />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App
