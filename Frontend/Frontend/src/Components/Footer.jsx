import React from "react";

export default function Footer() {
  return (
    <footer className="w-full border-t border-slate-800 mt-12 bg-transparent">
      <div className="max-w-7xl mx-auto px-4 py-6 text-sm text-slate-400">
        © {new Date().getFullYear()} LearnFin — built with care
      </div>
    </footer>
  );
}
