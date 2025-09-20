// src/pages/NotFound.jsx
import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <section className="text-center py-24">
      <h1 className="text-3xl font-bold mb-2">404</h1>
      <p className="text-slate-400 mb-6">Page not found</p>
      <Link to="/dashboard" className="px-4 py-2 rounded-xl bg-indigo-500/90 hover:bg-indigo-500">Go home</Link>
    </section>
  );
}
