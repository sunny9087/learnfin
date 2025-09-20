// src/Components/Navbar.jsx
import { Link, NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext.jsx";

const linkClass = ({ isActive }) =>
  `px-3 py-2 rounded-xl text-sm font-medium hover:bg-slate-800/60 transition-colors ${
    isActive ? "bg-slate-800/80 text-white" : "text-slate-300"
  }`;

export default function Navbar() {
  const { user, logout } = useAuth();

  return (
    <header
      className="sticky top-0 z-40 border-b border-slate-800 backdrop-blur supports-[backdrop-filter]:bg-slate-900/80"
      role="banner"
    >
      <div className="container mx-auto h-14 px-4 flex items-center justify-between">
        <Link to="/" className="font-bold tracking-wide text-lg">
          LearnFin
        </Link>

        <nav aria-label="Main navigation" className="flex items-center gap-1">
          <NavLink to="/" className={linkClass} end>
            Home
          </NavLink>

          <NavLink to="/dashboard" className={linkClass}>
            Dashboard
          </NavLink>

          <NavLink to="/charts" className={linkClass}>
            Charts
          </NavLink>

          <NavLink to="/predictions" className={linkClass}>
            Predictions
          </NavLink>

          <NavLink to="/screeners" className={linkClass}>
            Screeners
          </NavLink>

          <NavLink to="/demo" className={linkClass}>
            Demo
          </NavLink>

          <NavLink to="/positions" className={linkClass}>
            Positions
          </NavLink>
          <NavLink to="/summary" className={linkClass}>
          </NavLink>
          <NavLink to="/about" className={linkClass}>
            About
          </NavLink>
        </nav>

        <div className="flex items-center gap-3">
          {user ? (
            <>
              <span className="text-sm text-slate-300" aria-hidden={false}>
                Hi, <span className="font-medium text-white">{user.name || user.email}</span>
              </span>
              <button
                onClick={logout}
                className="px-3 py-2 text-sm rounded-xl border border-slate-700 hover:bg-slate-800/60 transition-colors"
                aria-label="Logout"
              >
                Logout
              </button>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="px-3 py-2 text-sm rounded-xl border border-slate-700 hover:bg-slate-800/60 transition-colors"
              >
                Login
              </Link>
              <Link
                to="/register"
                className="px-3 py-2 text-sm rounded-xl bg-indigo-500/90 hover:bg-indigo-600 text-white transition-colors"
              >
                Register
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
