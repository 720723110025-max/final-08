import { useAuth } from '../context/AuthContext'
import { UserRound } from 'lucide-react'
export default function Profile(){
 const {user,logout}=useAuth()
 return <><div className="title-row"><h1>Profile</h1></div><section className="card profile-card"><div className="profile-avatar"><UserRound/></div><h2>{user?.full_name}</h2><p>{user?.email}</p><div className="status-row"><span>Account created</span><strong>{user?.created_at?new Date(user.created_at).toLocaleDateString():''}</strong></div><button className="logout-button" onClick={async()=>{await logout();window.location.href='/login'}}>Logout</button></section></>
}
