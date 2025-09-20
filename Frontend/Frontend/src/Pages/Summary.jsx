// src/pages/Summary.jsx
import React, { useEffect, useState } from "react";
import api from "../lib/api";

export default function Summary() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchSummary() {
      try {
        // 🔹 Adjust account id if needed
        const res = await api.get("/accounts/1/summary");
        setSummary(res.data ?? res);
      } catch (err) {
        console.error("Error fetching summary:", err);
        setError(err.message || "Failed to fetch summary");
      } finally {
        setLoading(false);
      }
    }
    fetchSummary();
  }, []);

  return (
    <main className="p-6 min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      <div className="bg-slate-900/80 backdrop-blur rounded-xl p-6 border border-white/10 shadow-2xl">
        <h2 className="text-2xl font-bold text-slate-100 mb-6">Portfolio Summary</h2>

        {loading && <p className="text-slate-400">Loading summary…</p>}
        {error && <p className="text-red-400">Error: {error}</p>}

        {summary && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <SummaryCard label="Invested Value" value={summary.invested_value} color="text-slate-300" />
            <SummaryCard label="Current Value" value={summary.current_value} color="text-indigo-400" />
            <SummaryCard label="Cash Balance" value={summary.cash_balance} color="text-green-400" />
            <SummaryCard label="Total P/L" value={summary.total_pl} color={summary.total_pl >= 0 ? "text-green-400" : "text-red-400"} />
          </div>
        )}
      </div>
    </main>
  );
}

function SummaryCard({ label, value, color }) {
  return (
    <div className="bg-slate-800/60 rounded-lg p-4 border border-slate-700">
      <p className="text-sm text-slate-400">{label}</p>
      <p className={`text-2xl font-bold ${color}`}>₹{Number(value).toFixed(2)}</p>
    </div>
  );
}
