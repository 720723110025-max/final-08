import { NavLink, Navigate, Outlet, useLocation } from 'react-router-dom'
import { LayoutDashboard, Upload, History, ChartNoAxesCombined, Info, Settings, UserRound, LogOut, ShieldCheck } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

const items = [
  ['Dashboard', '/dashboard', LayoutDashboard],
  ['Upload', '/upload', Upload],
  ['History', '/history', History],
  ['Statistics', '/statistics', ChartNoAxesCombined],
  ['About', '/about', Info],
  ['Settings', '/settings', Settings],
  ['Profile', '/profile', UserRound],
]

export default function Layout() {
  const { user, loading, logout } = useAuth()
  const location = useLocation()
  if (loading) return <div className="loading-screen">Loading...</div>
  if (!user) return <Navigate to="/login" replace />
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand"><ShieldCheck /><div><strong>DeepFake Detection</strong><small>Using CNN Model</small></div></div>
        <nav>{items.map(([label, path, Icon]) => (
          <NavLink key={path} to={path} className={({ isActive }) => isActive ? 'active' : ''}>
            <Icon size={18}/><span>{label}</span>
          </NavLink>
        ))}</nav>
        <button className="logout-link" onClick={async () => { await logout(); window.location.href = '/login' }}><LogOut size={18}/>Logout</button>
      </aside>
      <main className="main-area">
        <header className="topbar"><span></span><NavLink to="/profile" className="user-chip"><UserRound size={18}/>{user.full_name}</NavLink></header>
        <div key={location.pathname} className="page" data-aos="fade-up" data-aos-duration="550"><Outlet /></div>
      </main>
    </div>
  )
}
