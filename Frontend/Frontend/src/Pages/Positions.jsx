// src/pages/Positions.jsx
import React, { useEffect, useState } from "react";
import api from "../lib/api";

export default function Positions() {
  const [positions, setPositions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchPositions() {
      try {
        // 🔹 adjust account id (1 is placeholder)
        const res = await api.get("/accounts/1/positions");
        // some backends return { positions: [...] }
        setPositions(Array.isArray(res.data) ? res.data : res.data.positions ?? []);
      } catch (err) {
        console.error("Error fetching positions:", err);
        setError(err.message || "Failed to fetch positions");
      } finally {
        setLoading(false);
      }
    }
    fetchPositions();
  }, []);

  return (
    <main className="p-6 min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      <div className="bg-slate-900/80 backdrop-blur rounded-xl p-6 border border-white/10 shadow-2xl">
        <h2 className="text-2xl font-bold text-slate-100 mb-6">Positions</h2>

        {loading && <p className="text-slate-400">Loading positions…</p>}
        {error && <p className="text-red-400">Error: {error}</p>}

        {!loading && !error && positions.length === 0 && (
          <p className="text-slate-400">No positions found.</p>
        )}

        {!loading && !error && positions.length > 0 && (
          <div className="overflow-x-auto">
            <table className="min-w-full text-sm">
              <thead>
                <tr className="text-left text-slate-300 border-b border-slate-700">
                  <th className="py-2 px-3">Symbol</th>
                  <th className="py-2 px-3">Quantity</th>
                  <th className="py-2 px-3">Avg Price</th>
                  <th className="py-2 px-3">Current Price</th>
                  <th className="py-2 px-3">P/L</th>
                </tr>
              </thead>
              <tbody>
                {positions.map((p, i) => {
                  const symbol = p.symbol ?? p.ticker ?? p.instrument;
                  const qty = p.quantity ?? p.qty ?? 0;
                  const avg = p.avg_price ?? p.average_price ?? 0;
                  const current = p.current_price ?? p.current ?? 0;
                  const pl = (current - avg) * qty;
                  const plClass = pl >= 0 ? "text-green-400" : "text-red-400";

                  return (
                    <tr key={p.id ?? i} className="border-b border-slate-800">
                      <td className="py-2 px-3">{symbol}</td>
                      <td className="py-2 px-3">{qty}</td>
                      <td className="py-2 px-3">₹{avg.toFixed(2)}</td>
                      <td className="py-2 px-3">₹{current.toFixed(2)}</td>
                      <td className={`py-2 px-3 ${plClass}`}>₹{pl.toFixed(2)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </main>
  );
}
