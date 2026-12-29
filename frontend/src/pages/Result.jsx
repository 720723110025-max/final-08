import { useEffect, useState } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { AlertTriangle, CircleCheck, Download, Upload } from 'lucide-react'
import api from '../services/api'

export default function Result() {
  const { id } = useParams()
  const location = useLocation()
  const navigate = useNavigate()
  const [result,setResult]=useState(location.state||null)
  useEffect(()=>{ if(!result&&id) api.get(`/history/${id}`).then(r=>setResult(r.data)).catch(()=>{}) },[id])
  if(!result) return <><div className="title-row"><h1>Detection Result</h1></div><div className="card empty-state">No result selected. <button onClick={()=>navigate('/upload')}>Upload media</button></div></>
  const fake=result.prediction==='FAKE'
  const download=async()=>{
    if(!result.heatmap_file)return
    const r=await api.get(result.heatmap_file,{responseType:'blob'})
    const url=URL.createObjectURL(r.data);const a=document.createElement('a');a.href=url;a.download='deepfake-result.jpg';a.click();URL.revokeObjectURL(url)
  }
  return <>
    <div className="title-row"><div><h1>DeepFake Detection Result</h1><p>Results using ResNet18 CNN Model</p></div><button className="upload-another" onClick={()=>navigate('/upload')}><Upload/>Upload Another</button></div>
    <div className="result-grid">
      <section className="card media-card"><h2>Uploaded Media</h2>{result.original_file?<img src={`http://localhost:5000${result.original_file}`} alt="Uploaded media"/>:<div className="placeholder"/>}<div className="file-details"><div><span>File name</span><strong>{result.filename||'Uploaded media'}</strong></div><div><span>Resolution</span><strong>{result.resolution||'Video'}</strong></div></div></section>
      <section className="card prediction-card"><h2>Prediction Result</h2><div className={`prediction ${fake?'fake':'real'}`}><div className="prediction-icon">{fake?<AlertTriangle/>:<CircleCheck/>}</div><strong>{fake?'DEEPFAKE':'REAL'}</strong></div><p>{fake?'This image is predicted to be AI-generated (DeepFake).':'This image is predicted to be a real image.'}</p><span>Confidence Score</span><strong className={`confidence ${fake?'red':'green'}`}>{result.confidence?.toFixed(1)}%</strong><div className="confidence-bar"><span className={fake?'red':'green'} style={{width:`${result.confidence}%`}}/></div></section>
    </div>
    <section className="card grad-section"><h2>Explanation (Grad-CAM Heatmap)</h2><div className="grad-grid">{result.heatmap_file&&<img src={`http://localhost:5000${result.heatmap_file}`} alt="Grad-CAM heatmap"/>}<div className="interpretation"><h3>Interpretation</h3><p>The heatmap highlights regions that contributed most strongly to the CNN prediction. Warmer colors indicate higher manipulation influence.</p></div><button className="download-btn" onClick={download}><Download/>Download Result</button></div></section>
    <section className="card detail-strip"><div><span>Model Used</span><strong>{result.model||'ResNet18 CNN'}</strong></div><div><span>Face Detector</span><strong>{result.face_detector||'RetinaFace'}</strong></div><div><span>Processing Time</span><strong>{result.processing_time}s</strong></div><div><span>Result</span><strong className={fake?'text-red':'text-green'}>{fake?'DEEPFAKE':'REAL'}</strong></div></section>
  </>
}
