// Dashboard.jsx — Main page. Shows live alerts + stat bar + unlock button.
// Auto-refreshes every 3 seconds using setInterval.

import React, { useState, useEffect } from 'react'
import axios  from 'axios'
import moment from 'moment'

const API = 'http://localhost:8000'  // change to Railway URL after deployment

const BADGE = {
  LOW:      { bg:'#052e16', border:'#166534', color:'#86efac' },
  MEDIUM:   { bg:'#431407', border:'#92400e', color:'#fcd34d' },
  HIGH:     { bg:'#431407', border:'#c2410c', color:'#fb923c' },
  CRITICAL: { bg:'#450a0a', border:'#991b1b', color:'#fca5a5' },
}

export default function Dashboard() {
  const [alerts,    setAlerts]    = useState([])
  const [encrypted, setEncrypted] = useState(false)
  const [password,  setPassword]  = useState('')
  const [msg,       setMsg]       = useState('')

  // Fetch alerts every 3 seconds automatically
  useEffect(() => {
    const fetch = () => axios.get(`${API}/alerts`)
      .then(r => {
        setAlerts(r.data)
        setEncrypted(r.data.some(a => a.severity === 'CRITICAL'))
      }).catch(() => {})
    fetch()
    const timer = setInterval(fetch, 3000)
    return () => clearInterval(timer)  // cleanup on unmount
  }, [])

  const handleUnlock = () => {
    axios.post(`${API}/unlock`, { password })
      .then(() => { setMsg('✓ Files decrypted and restored'); setEncrypted(false) })
      .catch(() => setMsg('✗ Wrong password or key.key missing'))
  }

  const critical = alerts.filter(a => a.severity === 'CRITICAL').length
  const high     = alerts.filter(a => a.severity === 'HIGH').length

  return (
    <div style={{padding:'24px', maxWidth:'900px', margin:'0 auto'}}>

      {/* Stat bar */}
      <div style={{display:'flex', gap:'12px', marginBottom:'24px', flexWrap:'wrap'}}>
        {[
          {label:'Status',   val: encrypted ? '🔴 LOCKED' : '🟢 ACTIVE'},
          {label:'Alerts',   val: alerts.length},
          {label:'Critical', val: critical},
          {label:'High',     val: high},
        ].map(({label,val}) => (
          <div key={label} style={{background:'#0f1526', border:'1px solid #1e2a4a',
               borderRadius:'10px', padding:'14px 20px', flex:'1', minWidth:'120px'}}>
            <div style={{fontSize:'11px', color:'#64748b', textTransform:'uppercase', letterSpacing:'1px'}}>{label}</div>
            <div style={{fontSize:'22px', fontWeight:'800', color:'#f8fafc', marginTop:'4px'}}>{val}</div>
          </div>
        ))}
      </div>

      {/* Unlock section — shows only after CRITICAL */}
      {encrypted && (
        <div style={{background:'#450a0a', border:'1px solid #991b1b', borderRadius:'10px',
                     padding:'16px', marginBottom:'20px'}}>
          <div style={{color:'#fca5a5', fontWeight:'700', marginBottom:'10px'}}>🔐 Files Encrypted — Threat Detected</div>
          <div style={{display:'flex', gap:'8px', flexWrap:'wrap'}}>
            <input type="password" placeholder="Admin password" value={password}
              onChange={e => setPassword(e.target.value)}
              style={{background:'#0a0e1a', border:'1px solid #991b1b', color:'#e2e8f0',
                      padding:'8px 12px', borderRadius:'6px', fontSize:'13px'}} />
            <button onClick={handleUnlock}
              style={{background:'#991b1b', color:'white', border:'none', padding:'8px 16px',
                      borderRadius:'6px', fontWeight:'700', cursor:'pointer'}}>Unlock Files</button>
          </div>
          {msg && <div style={{marginTop:'8px', fontSize:'13px', color:'#86efac'}}>{msg}</div>}
        </div>
      )}

      {/* Alert list */}
      <div style={{fontSize:'11px', color:'#64748b', textTransform:'uppercase', letterSpacing:'1px', marginBottom:'12px'}}>
        Live Alerts — auto-refreshing
      </div>
      {alerts.length === 0 ? (
        <div style={{color:'#64748b', fontSize:'14px'}}>No alerts yet. Start the agent and trigger an event.</div>
      ) : alerts.map(a => {
        const b = BADGE[a.severity] || BADGE.LOW
        return (
          <div key={a.id} style={{background: b.bg, border:`1px solid ${b.border}`,
               borderRadius:'8px', padding:'12px 16px', marginBottom:'8px',
               display:'flex', alignItems:'center', gap:'12px', flexWrap:'wrap'}}>
            <span style={{background:b.border, color:'white', fontSize:'10px', fontWeight:'800',
                          padding:'2px 8px', borderRadius:'4px', minWidth:'64px', textAlign:'center'}}>
              {a.severity}
            </span>
            <span style={{color: b.color, fontFamily:'monospace', fontSize:'13px', flex:'1'}}>
              {a.file_path.split('/').pop().split('\\').pop()}
            </span>
            <span style={{color:'#64748b', fontSize:'12px'}}>{a.process}</span>
            <span style={{color:'#475569', fontSize:'11px'}}>{moment(a.timestamp).fromNow()}</span>
          </div>
        )
      })}
    </div>
  )
}
