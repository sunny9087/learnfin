import { Link, NavLink } from "react-router-dom"

const link = ({ isActive }) =>
  `px-3 py-2 rounded-xl text-sm font-medium hover:bg-slate-800/60 ${
    isActive ? "bg-slate-800/80" : "text-slate-300"
  }`

export default function Navbar() {
  return (
    <header className="sticky top-0 z-40 border-b border-slate-800 backdrop-blur supports-[backdrop-filter]:bg-slate-900/80">
      <div className="container mx-auto h-14 px-4 flex items-center justify-between">
        <Link to="/dashboard" className="font-bold tracking-wide">LearnFin</Link>
        <nav className="flex items-center gap-1">
          <NavLink to="/dashboard" className={link}>Dashboard</NavLink>
          <NavLink to="/predictions" className={link}>Predictions</NavLink>
          <NavLink to="/screeners" className={link}>Screeners</NavLink>
          <NavLink to="/demo" className={link}>Demo</NavLink>
          <NavLink to="/about" className={link}>About</NavLink>
        </nav>
        <div className="flex items-center gap-2">
          <Link to="/login" className="px-3 py-2 text-sm rounded-xl border border-slate-700 hover:bg-slate-800/60">Login</Link>
          <Link to="/register" className="px-3 py-2 text-sm rounded-xl bg-indigo-500/90 hover:bg-indigo-500 text-white">Register</Link>
        </div>
      </div>
    </header>
  )
}
