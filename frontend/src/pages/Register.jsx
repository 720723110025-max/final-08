import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ShieldCheck } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function Register() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ full_name:'', email:'', password:'', confirm:'', terms:false })
  const [error, setError] = useState('')
  const update = e => setForm({...form,[e.target.name]: e.target.type==='checkbox'?e.target.checked:e.target.value})
  const submit = async e => {
    e.preventDefault()
    if (form.password !== form.confirm) return setError('Passwords do not match')
    if (form.password.length < 8) return setError('Password must contain at least 8 characters')
    if (!form.terms) return setError('Please accept the terms and conditions')
    try { await register(form.full_name, form.email, form.password); navigate('/dashboard') }
    catch (e) { setError(e.response?.data?.error || 'Registration failed') }
  }
  const strength = form.password.length >= 12 ? 'Strong' : form.password.length >= 8 ? 'Good' : form.password ? 'Weak' : ''
  return <div className="auth-page"><form className="auth-card" data-aos="zoom-in" data-aos-duration="650" onSubmit={submit}>
    <div className="auth-logo"><ShieldCheck/><div><strong>DeepFake Detection</strong><small>Create account</small></div></div>
    <h1>Create account</h1>{error&&<div className="form-error">{error}</div>}
    <label>Full name<input name="full_name" value={form.full_name} onChange={update} required/></label>
    <label>Email address<input type="email" name="email" value={form.email} onChange={update} required/></label>
    <label>Password<input type="password" name="password" value={form.password} onChange={update} required/><small className={`strength ${strength.toLowerCase()}`}>{strength}</small></label>
    <label>Confirm password<input type="password" name="confirm" value={form.confirm} onChange={update} required/></label>
    <label className="terms"><input type="checkbox" name="terms" checked={form.terms} onChange={update}/>I agree to the terms and conditions</label>
    <button className="primary-btn" type="submit">Create account</button>
    <div className="auth-link">Already registered? <Link to="/login">Sign in</Link></div>
  </form></div>
}
