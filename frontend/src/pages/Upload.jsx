import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { UploadCloud, Image, Video } from 'lucide-react'
import api from '../services/api'

export default function UploadPage() {
  const [file, setFile] = useState(null)
  const [preview, setPreview] = useState('')
  const [progress, setProgress] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const input = useRef()
  const navigate = useNavigate()
  const select = f => {
    setError('')
    if (!f) return
    setFile(f)
    setPreview(f.type.startsWith('image/') ? URL.createObjectURL(f) : '')
  }
  const analyze = async () => {
    if (!file) return setError('Please select an image or video')
    setLoading(true); setProgress(10)
    const form = new FormData()
    form.append('file', file)
    const isVideo = ['video/mp4','video/x-msvideo','video/quicktime'].includes(file.type)
    try {
      const { data } = await api.post(isVideo ? '/predict/video' : '/predict/image', form, {
        headers:{'Content-Type':'multipart/form-data'},
        onUploadProgress:e=>setProgress(Math.round(e.loaded/e.total*90))
      })
      setProgress(100)
      navigate(`/result/${data.id}`, { state: data })
    } catch(e) { setError(e.response?.data?.error || 'Detection failed') }
    finally { setLoading(false) }
  }
  return <>
    <div className="title-row"><div><h1>Upload Media</h1><p>Analyze an image or video for deepfake manipulation</p></div></div>
    <div className="upload-layout">
      <section className="card upload-card" onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();select(e.dataTransfer.files[0])}}>
        {preview ? <img className="preview" src={preview} alt="Preview"/> : <div className="upload-empty"><UploadCloud/><h2>Drop a file here</h2><p>or click to browse</p></div>}
        <input ref={input} type="file" accept="image/jpeg,image/png,image/jpg,video/mp4,video/avi,video/mov" onChange={e=>select(e.target.files[0])} hidden/>
        <button className="browse-btn" onClick={()=>input.current.click()}>{file?<><Image/>Change file</>:<><UploadCloud/>Choose file</>}</button>
        {file&&<div className="file-name">{file.name}</div>}
      </section>
      <section className="card action-card"><h2>Analysis settings</h2><div className="model-info"><span>Model</span><strong>ResNet18 CNN</strong></div><div className="model-info"><span>Face detector</span><strong>RetinaFace</strong></div><div className="model-info"><span>Explainability</span><strong>Grad-CAM</strong></div>
        {progress>0&&<div className="progress"><span style={{width:`${progress}%`}}/></div>}
        {error&&<div className="form-error">{error}</div>}
        <button className="primary-btn" onClick={analyze} disabled={loading}>{loading?'Analyzing...':'Analyze media'}</button>
      </section>
    </div>
  </>
}
