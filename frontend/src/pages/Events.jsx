// Events.jsx — Full event history. Shows all 100 latest events.

import React, { useState, useEffect } from 'react'
import axios  from 'axios'
import moment from 'moment'

const API = 'http://localhost:8000'

const SEV_COLOR = { LOW:'#86efac', MEDIUM:'#fcd34d', HIGH:'#fb923c', CRITICAL:'#fca5a5' }

export default function Events() {
  const [events, setEvents] = useState([])

  useEffect(() => {
    axios.get(`${API}/events`).then(r => setEvents(r.data)).catch(() => {})
  }, [])

  return (
    <div style={{padding:'24px', maxWidth:'1000px', margin:'0 auto'}}>
      <div style={{fontSize:'11px', color:'#64748b', textTransform:'uppercase', letterSpacing:'1px', marginBottom:'14px'}}>
        Event History — {events.length} events
      </div>

      {/* Table header */}
      <div style={{display:'grid', gridTemplateColumns:'100px 80px 100px 1fr 120px 110px',
                   gap:'8px', padding:'8px 12px', fontSize:'11px', color:'#64748b',
                   textTransform:'uppercase', letterSpacing:'1px', borderBottom:'1px solid #1e2a4a'}}>
        {['Time','Severity','Event','File','Process','When'].map(h => <span key={h}>{h}</span>)}
      </div>

      {events.map(e => (
        <div key={e.id} style={{display:'grid', gridTemplateColumns:'100px 80px 100px 1fr 120px 110px',
             gap:'8px', padding:'10px 12px', borderBottom:'1px solid #0f1526', fontSize:'12px',
             alignItems:'center', background: e.severity==='CRITICAL' ? 'rgba(239,68,68,0.05)' : 'transparent'}}>
          <span style={{color:'#475569', fontFamily:'monospace', fontSize:'11px'}}>
            {moment(e.timestamp).format('HH:mm:ss')}
          </span>
          <span style={{color: SEV_COLOR[e.severity]||'#e2e8f0', fontWeight:'700', fontSize:'11px'}}>
            {e.severity}
          </span>
          <span style={{color:'#94a3b8'}}>{e.event_type}</span>
          <span style={{color:'#e2e8f0', fontFamily:'monospace', overflow:'hidden', textOverflow:'ellipsis', whiteSpace:'nowrap'}}>
            {e.file_path.split('/').pop().split('\\').pop()}
          </span>
          <span style={{color:'#64748b', fontFamily:'monospace'}}>{e.process}</span>
          <span style={{color:'#475569'}}>{moment(e.timestamp).fromNow()}</span>
        </div>
      ))}
    </div>
  )
}
