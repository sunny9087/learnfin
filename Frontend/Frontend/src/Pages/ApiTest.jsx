// src/pages/ApiTest.jsx
import React, { useEffect, useState } from "react";
import api from "../lib/api";

export default function ApiTest() {
  const [status, setStatus] = useState({ loading: true, data: null, error: null });

  useEffect(() => {
    async function check() {
      try {
        // 🔹 Try a simple endpoint from your FastAPI
        const res = await api.get("/health"); // adjust if your backend doesn't have /health
        setStatus({ loading: false, data: res.data, error: null });
      } catch (err) {
        console.error(err);
        setStatus({ loading: false, data: null, error: err.message });
      }
    }
    check();
  }, []);

  if (status.loading) return <div className="p-6 text-slate-200">Checking backend...</div>;
  if (status.error) return <div className="p-6 text-red-400">Error: {status.error}</div>;

  return (
    <div className="p-6">
      <h2 className="text-lg font-semibold text-slate-100">Backend reachable ✅</h2>
      <pre className="mt-4 p-3 bg-slate-800/60 rounded text-sm text-slate-200">
        {JSON.stringify(status.data, null, 2)}
      </pre>
    </div>
  );
}
