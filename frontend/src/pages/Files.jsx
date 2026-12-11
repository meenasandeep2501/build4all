// Files.jsx — Shows what files are being monitored.

import React from 'react'

const CANARY_FILES = [
  'Q4_Financial_Report_2025.xlsx',
  'employee_salaries_private.csv',
  'server_passwords_backup.txt',
  'client_database_export.csv',
  'admin_credentials_old.txt'
]

export default function Files() {
  return (
    <div style={{padding:'24px', maxWidth:'700px', margin:'0 auto'}}>

      <div style={{background:'#0f1526', border:'1px solid #1e2a4a', borderRadius:'10px', padding:'20px', marginBottom:'16px'}}>
        <div style={{fontSize:'11px', color:'#64748b', textTransform:'uppercase', letterSpacing:'1px', marginBottom:'14px'}}>
          Canary Trap Files — {CANARY_FILES.length} Active
        </div>
        {CANARY_FILES.map(f => (
          <div key={f} style={{display:'flex', alignItems:'center', gap:'10px',
               padding:'9px 0', borderBottom:'1px solid #0f1526'}}>
            <span style={{width:'8px', height:'8px', borderRadius:'50%', background:'#ef4444', flexShrink:'0'}}></span>
            <span style={{fontFamily:'monospace', fontSize:'13px', color:'#e2e8f0'}}>{f}</span>
            <span style={{marginLeft:'auto', fontSize:'11px', color:'#ef4444', fontWeight:'600'}}>TRAP</span>
          </div>
        ))}
      </div>

      <div style={{background:'#0f1526', border:'1px solid #1e2a4a', borderRadius:'10px', padding:'20px'}}>
        <div style={{fontSize:'11px', color:'#64748b', textTransform:'uppercase', letterSpacing:'1px', marginBottom:'10px'}}>
          Protected Folder
        </div>
        <div style={{fontFamily:'monospace', fontSize:'14px', color:'#93c5fd'}}>agent/protected_files/</div>
        <div style={{fontSize:'12px', color:'#64748b', marginTop:'6px'}}>
          All files here are monitored 24/7. Any suspicious access triggers an alert.
        </div>
      </div>
    </div>
  )
}
