import { useState } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { ArrowRight, Eye, EyeOff, ScanFace, ShieldCheck } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import '../styles/login.css'

export default function Login() {
  const { user, login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [remember, setRemember] = useState(false)
  const [show, setShow] = useState(false)
  const [error, setError] = useState('')
  if (user) return <Navigate to="/dashboard" replace />
  const submit = async (event) => {
    event.preventDefault()
    setError('')
    try { await login(email, password, remember); navigate('/dashboard') }
    catch (e) { setError(e.response?.data?.error || 'Login failed') }
  }
  return <div className="auth-page login-page">
    <section className="login-visual" data-aos="fade-right" data-aos-duration="750">
      <img className="login-background-image" src="/deepfake-login-bg.svg" alt="AI facial authenticity scan visualization" />
      <div className="visual-scan-card" data-aos="zoom-in" data-aos-delay="250">
        <span className="scan-card-icon"><ScanFace size={21}/></span>
        <div><strong>Detection workflow</strong><small>Face scan · CNN · Heatmap</small></div>
      </div>
      <div className="login-visual-content">
        <div className="visual-badge"><ShieldCheck size={18}/>AI MEDIA AUTHENTICITY</div>
        <h1>See beyond<br/>what looks real.</h1>
        <p>Analyze images and videos with CNN-based deepfake detection and visual explanations.</p>
        <div className="visual-tech">
          <span>ResNet18 CNN</span><span>RetinaFace</span><span>Grad-CAM</span>
        </div>
      </div>
    </section>
    <section className="login-panel">
      <form className="auth-card" data-aos="fade-left" data-aos-duration="750" onSubmit={submit}>
        <div className="auth-logo"><ShieldCheck/><div><strong>DeepFake Detection</strong><small>CNN + RetinaFace</small></div></div>
        <div className="login-form-heading">
          <span>ACCOUNT ACCESS</span>
          <h1>Welcome back</h1>
          <p>Sign in to continue to your detection workspace.</p>
        </div>
        {error && <div className="form-error">{error}</div>}
        <label>Email address<input type="email" value={email} onChange={e=>setEmail(e.target.value)} required /></label>
        <label>Password<div className="password-field"><input type={show?'text':'password'} value={password} onChange={e=>setPassword(e.target.value)} required/><button type="button" onClick={()=>setShow(!show)}>{show?<EyeOff/>:<Eye/>}</button></div></label>
        <div className="auth-options"><label><input type="checkbox" checked={remember} onChange={e=>setRemember(e.target.checked)} />Remember me</label><button type="button" onClick={()=>alert('Password reset requires a configured email provider. Please contact the administrator.')}>Forgot password?</button></div>
        <button className="primary-btn" type="submit">Sign in<ArrowRight size={17}/></button>
        <div className="auth-link">New here? <Link to="/register">Create an account</Link></div>
      </form>
    </section>
  </div>
}
