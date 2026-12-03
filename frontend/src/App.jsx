import React, { useEffect, useState } from 'react'

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
export default function App() {
  const [token, setToken] = useState(localStorage.getItem('flowsuite_access') || '')
  const [mode, setMode] = useState('login')
  const [form, setForm] = useState({name:'',email:'',password:'',organization_name:''})
  const [me, setMe] = useState(null)
  const [usage, setUsage] = useState(null)
  const [projects, setProjects] = useState([])
  const [projectName, setProjectName] = useState('')
  const [message, setMessage] = useState('')
  async function api(path, options={}) {
    const response = await fetch(`${API}${path}`, { ...options, headers: {
      'Content-Type':'application/json', ...(token ? {Authorization:`Bearer ${token}`} : {}), ...(options.headers || {})
    }})
    const data = await response.json().catch(()=>({}))
    if (!response.ok) throw new Error(data.message || data.error?.message || JSON.stringify(data))
    return data
  }
  async function auth(e) {
    e.preventDefault(); setMessage('')
    try {
      const data = await api(mode === 'login' ? '/auth/login/' : '/auth/register/', {method:'POST', body:JSON.stringify(form)})
      localStorage.setItem('flowsuite_access',data.access); setToken(data.access); setMessage('Welcome to FlowSuite!')
    } catch (err) { setMessage(err.message) }
  }
  async function load() {
    try {
      const [m,u,p] = await Promise.all([api('/me/'),api('/usage/'),api('/projects/')])
      setMe(m); setUsage(u); setProjects(p.results || p)
    } catch(err) { setMessage(err.message) }
  }
  useEffect(()=>{ if(token) load() },[token])
  async function createProject(e) {
    e.preventDefault()
    try { await api('/projects/',{method:'POST',body:JSON.stringify({name:projectName})}); setProjectName(''); setMessage('Project created.'); load() }
    catch(err) { setMessage(err.message) }
  }
  function logout() { localStorage.removeItem('flowsuite_access'); setToken(''); setMe(null); setUsage(null); setProjects([]) }
  return <main className="shell">
    <header><div className="logo">F</div><div><h1>FlowSuite</h1><p>One workspace. Your whole team.</p></div>{token && <button className="outline" onClick={logout}>Log out</button>}</header>
    {!token ? <section className="auth card">
      <h2>{mode === 'login' ? 'Welcome back' : 'Create your workspace'}</h2>
      <p className="muted">Manage projects, tasks and customers in one place.</p>
      <form onSubmit={auth}>
        {mode==='register' && <><label>Your name<input required value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/></label><label>Organization name<input required value={form.organization_name} onChange={e=>setForm({...form,organization_name:e.target.value})}/></label></>}
        <label>Email<input type="email" required value={form.email} onChange={e=>setForm({...form,email:e.target.value})}/></label>
        <label>Password<input type="password" minLength="8" required value={form.password} onChange={e=>setForm({...form,password:e.target.value})}/></label>
        <button className="primary">{mode==='login'?'Log in':'Create account'}</button>
      </form>
      <button className="link" onClick={()=>setMode(mode==='login'?'register':'login')}>{mode==='login'?'New here? Create an account':'Already have an account? Log in'}</button>
    </section> : <section>
      {me && <div className="welcome"><div><h2>Hello, {me.user.name}</h2><p className="muted">{me.organization.name} · {me.role}</p></div><span className="badge">Workspace active</span></div>}
      {usage && <div className="stats">
        <div className="card stat"><span>Current plan</span><strong>{usage.plan}</strong><small>Subscription: {usage.subscription_status}</small></div>
        <div className="card stat"><span>Team seats</span><strong>{usage.seats.used} / {usage.seats.limit}</strong><small>Members in workspace</small></div>
        <div className="card stat"><span>Projects</span><strong>{usage.projects.used} / {usage.projects.limit ?? 'Unlimited'}</strong><small>Active projects</small></div>
      </div>}
      <div className="card"><div className="section-title"><div><h2>Projects</h2><p className="muted">Projects belonging to your organization</p></div></div>
        <form className="inline" onSubmit={createProject}><input placeholder="New project name" value={projectName} onChange={e=>setProjectName(e.target.value)} required/><button className="primary">Add project</button></form>
        <div className="project-list">{projects.map(p=><article key={p.id}><div className="project-icon">▦</div><div><strong>{p.name}</strong><p>{p.description || 'No description yet'}</p></div><span className="badge">{p.status}</span></article>)}
        {!projects.length && <p className="empty">No projects yet. Create your first project above.</p>}</div>
      </div>
      <div className="card"><h2>Next steps</h2><p className="muted">Use the API documentation to explore Tasks, Customers, Plans and Audit Logs.</p><a href="http://localhost:8000/api/docs/" target="_blank" rel="noreferrer">Open API documentation ↗</a></div>
    </section>}
    {message && <div className="notice">{message}</div>}
    <footer>FlowSuite · Python + Django REST Framework</footer>
  </main>
}
