// src/pages/Predictions.jsx
import { useEffect, useState, useRef } from "react";
import Layout from "../Components/Layout";
import Card from "../Components/Card";
import api from "../lib/api";

export default function PredictionsPage() {
  const [items, setItems] = useState([]);
  const [symbol, setSymbol] = useState("");
  const [limit] = useState(50); // page size
  const [offset, setOffset] = useState(0);
  const [total, setTotal] = useState(null);
  const [loading, setLoading] = useState(false);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState("");
  const mounted = useRef(false);

  async function loadPage({ reset = false } = {}) {
    try {
      if (reset) {
        setOffset(0);
        setTotal(null);
        setItems([]);
      }
      setLoading(reset);
      setLoadingMore(!reset);
      const res = await api.get("/api/predictions", {
        params: { limit, offset: reset ? 0 : offset, symbol: symbol || undefined },
      });
      // backend returns { results, total }
      const data = res.data;
      if (reset) {
        setItems(data.results || []);
      } else {
        setItems((prev) => [...prev, ...(data.results || [])]);
      }
      setTotal(data.total ?? null);
      setOffset((prev) => (reset ? (data.results?.length ?? 0) : prev + (data.results?.length ?? 0)));
    } catch (err) {
      setError(err.response?.data?.detail || err.message || "Failed to fetch predictions");
    } finally {
      setLoading(false);
      setLoadingMore(false);
    }
  }

  useEffect(() => {
    // initial load
    mounted.current = true;
    loadPage({ reset: true });
    return () => { mounted.current = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Search submit -> reset and fetch
  const onSearch = (e) => {
    e.preventDefault();
    setOffset(0);
    loadPage({ reset: true });
  };

  return (
    <Layout>
      <div className="space-y-6 px-4">
        <Card>
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
            <h1 className="text-2xl font-bold">Predictions</h1>
            <form onSubmit={onSearch} className="flex gap-2 items-center">
              <input
                value={symbol}
                onChange={(e) => setSymbol(e.target.value)}
                placeholder="Search symbol..."
                className="px-3 py-2 border rounded"
              />
              <button type="submit" className="px-3 py-2 bg-blue-600 text-white rounded">Search</button>
            </form>
          </div>
        </Card>

        <Card>
          <div className="text-sm text-slate-600 mb-4">
            {total !== null ? `Showing ${items.length} of ${total} results` : "Loading..."}
          </div>

          {error && <div className="text-red-600 mb-4">{error}</div>}

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {items.map((p, i) => (
              <div key={`${p.symbol}-${i}`} className="border rounded p-4 bg-white">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="font-bold text-lg">{p.symbol}</div>
                    <div className="text-sm text-slate-600">{p.model} • {p.confidence}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-slate-500">{p.direction}</div>
                    <div className="text-lg font-semibold">Target: {p.target}</div>
                  </div>
                </div>

                {p.recent_prices && (
                  <div className="mt-3">
                    <small className="text-xs text-slate-500">Recent</small>
                    <div className="flex gap-1 mt-1">
                      {p.recent_prices.map((pr, idx) => (
                        <div key={idx} className="h-6 flex-1" style={{
                          height: 24,
                          background: `linear-gradient(180deg, rgba(99,102,241,0.15), rgba(99,102,241,0.05))`,
                          borderRadius: 2,
                          display: "inline-block",
                          width: `${100 / p.recent_prices.length}%`
                        }} title={pr.toString()} />
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>

          <div className="mt-6 flex items-center justify-center">
            {loading && <div className="text-slate-600">Loading...</div>}
            {!loading && total !== null && items.length < total && (
              <button
                onClick={() => loadPage({ reset: false })}
                disabled={loadingMore}
                className="px-4 py-2 bg-blue-600 text-white rounded"
              >
                {loadingMore ? "Loading..." : "Load more"}
              </button>
            )}
            {!loading && total !== null && items.length >= total && (
              <div className="text-slate-600">All results loaded</div>
            )}
          </div>
        </Card>
      </div>
    </Layout>
  );
}
