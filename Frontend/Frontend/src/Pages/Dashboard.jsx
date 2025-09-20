import React from 'react';
import { useAuthStore } from '../stores/useAuthStore';
import { useDemoStore } from '../stores/useDemoStore';
import { format } from 'date-fns';


// Dashboard.jsx
// Simple mock dashboard for LearnFin. Plain JS + JSX (works with SWC).
// Shows demo wallet, recent demo orders, quick links, and small positions summary.

export default function Dashboard() {
  const user = useAuthStore((s) => s.user);
  const demoOrders = useDemoStore((s) => s.orders);

  // Mock balances (demo)
  const cash = 100000.0;
  const invested = demoOrders.reduce((acc, o) => acc + Number(o.total || 0), 0);
  const total = cash + invested;

  const recent = demoOrders.slice(0, 5);

  return (
    <div className="min-h-screen bg-slate-50 p-6">
      <div className="max-w-6xl mx-auto">
        <header className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold">Dashboard</h1>
            <p className="text-slate-600">Hello{user && user.name ? `, ${user.name}` : ''} — here’s your demo summary.</p>
          </div>
          <div className="text-sm text-slate-500">Last refreshed: {format(new Date(), 'PPpp')}</div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          <div className="lg:col-span-2">
            <div className="bg-white rounded-2xl p-6 shadow">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <div className="text-sm text-slate-500">Total portfolio</div>
                  <div className="text-2xl font-bold">₹{Number(total).toLocaleString()}</div>
                </div>
                <div className="text-right">
                  <div className="text-sm text-slate-500">Cash</div>
                  <div className="font-medium">₹{Number(cash).toLocaleString()}</div>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4 mt-4">
                <div className="p-4 bg-slate-50 rounded">
                  <div className="text-xs text-slate-500">Invested</div>
                  <div className="font-semibold">₹{Number(invested).toLocaleString()}</div>
                </div>
                <div className="p-4 bg-slate-50 rounded">
                  <div className="text-xs text-slate-500">Positions</div>
                  <div className="font-semibold">{demoOrders.length}</div>
                </div>
                <div className="p-4 bg-slate-50 rounded">
                  <div className="text-xs text-slate-500">Open Orders</div>
                  <div className="font-semibold">0</div>
                </div>
              </div>

              <div className="mt-6">
                <h3 className="font-semibold mb-3">Recent Demo Orders</h3>
                {recent.length === 0 ? (
                  <div className="text-sm text-slate-500">No demo orders yet. Try the Demo page.</div>
                ) : (
                  <ul className="space-y-3">
                    {recent.map((o) => (
                      <li key={o.timestamp} className="flex items-center justify-between p-3 bg-slate-50 rounded">
                        <div>
                          <div className="font-medium">{o.symbol} • {o.side}</div>
                          <div className="text-xs text-slate-500">{o.name}</div>
                        </div>
                        <div className="text-right">
                          <div className="font-semibold">₹{Number(o.total).toLocaleString()}</div>
                          <div className="text-xs text-slate-400">{format(new Date(o.timestamp), 'PPpp')}</div>
                        </div>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </div>
          </div>

          <aside>
            <div className="bg-white rounded-2xl p-6 shadow">
              <h3 className="font-semibold mb-3">Quick Actions</h3>
              <div className="flex flex-col gap-3">
                <a href="/demo" className="block text-center px-4 py-2 rounded bg-blue-600 text-white">Open Demo</a>
                <a href="/app/trade" className="block text-center px-4 py-2 rounded bg-green-600 text-white">Go to Trade</a>
                <a href="/app/positions" className="block text-center px-4 py-2 rounded bg-slate-100 text-slate-700">View Positions</a>
              </div>
            </div>

            <div className="bg-white rounded-2xl p-6 shadow mt-6">
              <h3 className="font-semibold mb-3">Account</h3>
              <div className="text-sm text-slate-600">{user && user.email ? user.email : 'guest@learnfin'}</div>
            </div>
          </aside>
        </div>
      </div>
    </div>
  );
}
