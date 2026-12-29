import { useEffect, useState } from 'react'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'
export default function Settings(){
 const {user,logout}=useAuth();const [health,setHealth]=useState('Checking');const [model,setModel]=useState(null)
 useEffect(()=>{api.get('/health').then(()=>setHealth('Connected')).catch(()=>setHealth('Unavailable'));api.get('/model-info').then(r=>setModel(r.data)).catch(()=>{})},[])
 return <><div className="title-row"><h1>Settings</h1></div><div className="settings-grid"><section className="card"><h2>Backend status</h2><div className="status-row"><span>API connection</span><strong className={health==='Connected'?'text-green':'text-red'}>{health}</strong></div><div className="status-row"><span>Database</span><strong>SQLite</strong></div></section><section className="card"><h2>Model information</h2><div className="status-row"><span>Architecture</span><strong>{model?.model||'ResNet18 CNN'}</strong></div><div className="status-row"><span>Face detector</span><strong>{model?.faceDetector||'RetinaFace'}</strong></div><div className="status-row"><span>Training status</span><strong className={model?.trained?'text-green':'text-red'}>{model?.trained?'Checkpoint available':'Checkpoint missing'}</strong></div></section><section className="card"><h2>Account</h2><div className="status-row"><span>User</span><strong>{user?.full_name}</strong></div><button className="logout-button" onClick={async()=>{await logout();window.location.href='/login'}}>Logout</button></section></div></>
}
