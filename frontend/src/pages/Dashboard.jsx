import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ScanFace, CircleCheck, TriangleAlert, Upload } from 'lucide-react'
import { Doughnut } from 'react-chartjs-2'
import { Chart as ChartJS, ArcElement, Tooltip, Legend } from 'chart.js'
import api from '../services/api'
ChartJS.register(ArcElement, Tooltip, Legend)

export default function Dashboard() {
  const [stats, setStats] = useState({total:0,real:0,fake:0})
  const [history, setHistory] = useState([])
  useEffect(() => {
    api.get('/statistics').then(r=>setStats(r.data)).catch(()=>{})
    api.get('/history?page=1&per_page=5').then(r=>setHistory(r.data.items)).catch(()=>{})
  }, [])
  const cards = [
    ['Total detections',stats.total,ScanFace,'blue'],['Real detections',stats.real,CircleCheck,'green'],['Fake detections',stats.fake,TriangleAlert,'red']
  ]
  return <>
    <div className="title-row"><div><h1>Dashboard</h1><p>Deepfake detection overview</p></div></div>
    <div className="stat-grid">{cards.map(([label,value,Icon,color])=><div className="stat-card" key={label}><div className={`icon-box ${color}`}><Icon/></div><div><span>{label}</span><strong>{value}</strong></div></div>)}</div>
    <div className="dashboard-grid">
      <section className="card"><h2>Recent detections</h2><div className="table-wrap"><table><thead><tr><th>Filename</th><th>Result</th><th>Confidence</th><th>Date</th></tr></thead><tbody>{history.map(r=><tr key={r.id}><td>{r.filename}</td><td><span className={`badge ${r.prediction.toLowerCase()}`}>{r.prediction}</span></td><td>{r.confidence.toFixed(1)}%</td><td>{new Date(r.created_at).toLocaleDateString()}</td></tr>)}</tbody></table>{!history.length&&<div className="empty-state">No detections yet</div>}</div></section>
      <section className="card chart-card"><h2>Real vs Fake</h2><div className="doughnut"><Doughnut data={{labels:['REAL','FAKE'],datasets:[{data:[stats.real,stats.fake],backgroundColor:['#22c55e','#ef4444'],borderWidth:0}]}} options={{plugins:{legend:{position:'bottom'}}}}/></div></section>
    </div>
    <div className="quick-grid"><Link className="quick-card" to="/upload"><Upload/><div><strong>Upload image</strong><span>JPG, JPEG or PNG</span></div></Link><Link className="quick-card" to="/upload"><Upload/><div><strong>Upload video</strong><span>MP4, AVI or MOV</span></div></Link></div>
  </>
}
