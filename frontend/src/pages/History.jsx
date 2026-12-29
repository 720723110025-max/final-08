import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Trash2, Eye } from 'lucide-react'
import api from '../services/api'

export default function History() {
  const [items,setItems]=useState([]);const [search,setSearch]=useState('');const [filter,setFilter]=useState('')
  const navigate=useNavigate()
  const load=()=>api.get(`/history?search=${encodeURIComponent(search)}&prediction=${filter}`).then(r=>setItems(r.data.items)).catch(()=>{})
  useEffect(load,[search,filter])
  const remove=async id=>{await api.delete(`/history/${id}`);load()}
  return <><div className="title-row"><div><h1>Detection History</h1><p>View your previous analysis results</p></div></div>
  <section className="card"><div className="history-controls"><input placeholder="Search filename..." value={search} onChange={e=>setSearch(e.target.value)}/><select value={filter} onChange={e=>setFilter(e.target.value)}><option value="">All results</option><option>REAL</option><option>FAKE</option></select></div>
  <div className="table-wrap"><table><thead><tr><th>Filename</th><th>Type</th><th>Prediction</th><th>Confidence</th><th>Date</th><th>Actions</th></tr></thead><tbody>{items.map(r=><tr key={r.id}><td>{r.filename}</td><td>{r.file_type}</td><td><span className={`badge ${r.prediction.toLowerCase()}`}>{r.prediction}</span></td><td>{r.confidence.toFixed(1)}%</td><td>{new Date(r.created_at).toLocaleString()}</td><td><button className="table-icon" onClick={()=>navigate(`/result/${r.id}`)}><Eye/></button><button className="table-icon danger" onClick={()=>remove(r.id)}><Trash2/></button></td></tr>)}</tbody></table>{!items.length&&<div className="empty-state">No history records</div>}</div></section></>
}
