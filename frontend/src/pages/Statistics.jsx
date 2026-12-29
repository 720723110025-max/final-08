import { useEffect, useState } from 'react'
import { Doughnut, Bar } from 'react-chartjs-2'
import { Chart as ChartJS, ArcElement, BarElement, CategoryScale, LinearScale, Tooltip, Legend } from 'chart.js'
import api from '../services/api'
ChartJS.register(ArcElement,BarElement,CategoryScale,LinearScale,Tooltip,Legend)
export default function Statistics(){
 const [stats,setStats]=useState({total:0,real:0,fake:0,trend:[]})
 useEffect(()=>{api.get('/statistics').then(r=>setStats(r.data)).catch(()=>{})},[])
 const labels=stats.trend.map(x=>x.date)
 return <><div className="title-row"><div><h1>Statistics</h1><p>Your detection analytics</p></div></div><div className="stat-grid"><div className="stat-card"><div><span>Total detections</span><strong>{stats.total}</strong></div></div><div className="stat-card"><div><span>Real percentage</span><strong>{stats.real_percentage||0}%</strong></div></div><div className="stat-card"><div><span>Fake percentage</span><strong>{stats.fake_percentage||0}%</strong></div></div></div><div className="dashboard-grid"><section className="card chart-card"><h2>Real vs Fake</h2><Doughnut data={{labels:['REAL','FAKE'],datasets:[{data:[stats.real,stats.fake],backgroundColor:['#22c55e','#ef4444']}]}}/></section><section className="card"><h2>Recent trends</h2><Bar data={{labels,datasets:[{label:'FAKE',data:stats.trend.map(x=>x.prediction==='FAKE'?1:0),backgroundColor:'#ef4444'},{label:'REAL',data:stats.trend.map(x=>x.prediction==='REAL'?1:0),backgroundColor:'#22c55e'}]}} options={{scales:{y:{beginAtZero:true,max:1}}}}/></section></div></>
}
