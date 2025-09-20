import React, { useMemo, useState, useEffect, useRef } from 'react';
import { Search, TrendingUp, TrendingDown, ArrowUpDown, RefreshCw, Activity, DollarSign, Zap, Star, X } from 'lucide-react';

const MOCK_STOCKS = [
  { symbol: 'RELIANCE', name: 'Reliance Industries', price: 2680.5, change: 0.6, volume: '2.1M', marketCap: '18.1T' },
  { symbol: 'TCS', name: 'Tata Consultancy Services', price: 3300.1, change: -0.3, volume: '890K', marketCap: '12.2T' },
  { symbol: 'INFY', name: 'Infosys', price: 1552.2, change: 0.1, volume: '1.4M', marketCap: '6.4T' },
  { symbol: 'HDFC', name: 'HDFC Bank', price: 1600.9, change: 1.2, volume: '3.2M', marketCap: '12.9T' },
  { symbol: 'ICICI', name: 'ICICI Bank', price: 920.3, change: -0.5, volume: '2.8M', marketCap: '6.5T' },
  { symbol: 'SBIN', name: 'State Bank of India', price: 720.0, change: 0.0, volume: '4.1M', marketCap: '6.4T' },
  { symbol: 'LT', name: 'Larsen & Toubro', price: 2400.8, change: 0.8, volume: '1.1M', marketCap: '3.4T' },
  { symbol: 'ITC', name: 'ITC Ltd', price: 438.6, change: -0.1, volume: '5.2M', marketCap: '5.5T' },
];

function formatNumber(n, decimals = 2) {
  return Number(n).toLocaleString(undefined, { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
}

function formatCurrency(n) {
  return `₹${formatNumber(n, 2)}`;
}

function useDebounced(value, delay = 220) {
  const [v, setV] = useState(value);
  useEffect(() => {
    const id = setTimeout(() => setV(value), delay);
    return () => clearTimeout(id);
  }, [value, delay]);
  return v;
}

export default function DemoPage({ onOpenTrade = () => {} }) {
  const [query, setQuery] = useState('');
  const [stocks, setStocks] = useState(MOCK_STOCKS);
  const stocksRef = useRef(stocks);
  const [sortBy, setSortBy] = useState({ key: 'symbol', dir: 'asc' });
  const [selected, setSelected] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [qty, setQty] = useState(1);
  const [viewMode, setViewMode] = useState('table');
  const [watchlist, setWatchlist] = useState(() => {
    try {
      const raw = localStorage.getItem('lf_watchlist');
      return raw ? JSON.parse(raw) : ['RELIANCE', 'TCS', 'HDFC'];
    } catch (e) {
      return ['RELIANCE', 'TCS', 'HDFC'];
    }
  });
  const [isUpdating, setIsUpdating] = useState(false);
  const updateCounterRef = useRef(0);
  const intervalRef = useRef(null);

  // keep ref synced so interval has access to latest stocks
  useEffect(() => { stocksRef.current = stocks; }, [stocks]);

  useEffect(() => {
    try { localStorage.setItem('lf_watchlist', JSON.stringify(watchlist)); } catch (e) {}
  }, [watchlist]);

  const simulatePriceUpdate = (symbol) => {
    updateCounterRef.current += 1;
    setIsUpdating(true);

    setStocks((s) =>
      s.map((st) => {
        if (symbol && st.symbol !== symbol) return st;
        const move = (Math.random() - 0.48) * (st.price * 0.002);
        const newPrice = Math.max(1, st.price + move);
        const changePct = ((newPrice - st.price) / st.price) * 100;
        return { ...st, price: Number(newPrice.toFixed(2)), change: Number(changePct.toFixed(2)) };
      })
    );

    setTimeout(() => {
      updateCounterRef.current -= 1;
      if (updateCounterRef.current <= 0) setIsUpdating(false);
    }, 500);
  };

  // single interval that reads from ref to avoid re-creating
  useEffect(() => {
    intervalRef.current = setInterval(() => {
      const currentStocks = stocksRef.current;
      if (!currentStocks || currentStocks.length === 0) return;
      const idx = Math.floor(Math.random() * currentStocks.length);
      simulatePriceUpdate(currentStocks[idx].symbol);
    }, 3000);
    return () => clearInterval(intervalRef.current);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const debouncedQuery = useDebounced(query, 220);

  const filtered = useMemo(() => {
    const q = debouncedQuery.trim().toLowerCase();
    let list = stocks.filter(
      (s) => s.symbol.toLowerCase().includes(q) || s.name.toLowerCase().includes(q)
    );
    return list.sort((a, b) => {
      const dir = sortBy.dir === 'asc' ? 1 : -1;
      if (sortBy.key === 'symbol') return a.symbol.localeCompare(b.symbol) * dir;
      if (sortBy.key === 'price') return (a.price - b.price) * dir;
      if (sortBy.key === 'change') return (a.change - b.change) * dir;
      return 0;
    });
  }, [stocks, debouncedQuery, sortBy]);

  const handleSort = (key) => {
    setSortBy((s) => ({ key, dir: s.key === key && s.dir === 'asc' ? 'desc' : 'asc' }));
  };

  const openBuy = (stock) => {
    setSelected(stock);
    setQty(1);
    setShowModal(true);
  };

  const confirmBuy = () => {
    if (!selected) return;
    const order = {
      symbol: selected.symbol,
      name: selected.name,
      qty: Number(qty),
      price: Number(selected.price),
      side: 'BUY',
      timestamp: new Date().toISOString(),
      total: Number((selected.price * Number(qty)).toFixed(2)),
    };
    simulatePriceUpdate(selected.symbol);
    onOpenTrade(order);
    setShowModal(false);

    // small success nudge
    setStocks((s) => s.map((st) => (st.symbol === selected.symbol ? { ...st, price: Number((st.price * 1.001).toFixed(2)) } : st)));
  };

  const toggleWatchlist = (symbol) => {
    setWatchlist((prev) => (prev.includes(symbol) ? prev.filter((s) => s !== symbol) : [...prev, symbol]));
  };

  const getSortIcon = (key) => {
    if (sortBy.key !== key) return <ArrowUpDown className="w-3 h-3 opacity-30" />;
    return sortBy.dir === 'asc' ? <TrendingUp className="w-3 h-3 text-blue-600" /> : <TrendingDown className="w-3 h-3 text-blue-600" />;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <div className="max-w-7xl mx-auto p-6">
        {/* Header */}
        <header className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">Trading Demo</h1>
            <p className="text-slate-600 mt-1">Experience real-time trading with simulated data</p>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2 px-3 py-2 bg-white rounded-full shadow-sm">
              <Activity className="w-4 h-4 text-green-500" />
              <span className="text-sm font-medium text-slate-700">Live Simulation</span>
            </div>
            <div className="text-sm text-slate-500">No real trades</div>
          </div>
        </header>

        {/* Controls */}
        <div className="bg-white/70 backdrop-blur-sm rounded-2xl shadow-lg border border-white/20 p-6 mb-8">
          <div className="flex flex-col sm:flex-row gap-4 items-start sm:items-center">
            <div className="relative flex-1 min-w-0">
              <Search className="absolute left-3 top-3 w-4 h-4 text-slate-400" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search stocks by symbol or company name..."
                aria-label="Search stocks"
                className="w-full pl-10 pr-4 py-3 rounded-xl border-0 bg-slate-50 focus:bg-white focus:ring-2 focus:ring-blue-500 focus:outline-none transition-all placeholder-slate-400"
              />
            </div>

            <div className="flex gap-3">
              <button
                type="button"
                onClick={() => setViewMode(viewMode === 'table' ? 'grid' : 'table')}
                aria-label="Toggle view mode"
                className="px-4 py-3 rounded-xl bg-slate-100 hover:bg-slate-200 transition-colors flex items-center gap-2 text-sm font-medium"
              >
                <Star className="w-4 h-4" />
                {viewMode === 'table' ? 'Grid' : 'Table'}
              </button>

              <button
                type="button"
                onClick={() => setStocks([...MOCK_STOCKS])}
                aria-label="Reset stocks"
                className="px-4 py-3 rounded-xl bg-slate-100 hover:bg-slate-200 transition-colors flex items-center gap-2 text-sm font-medium"
              >
                <RefreshCw className="w-4 h-4" />
                Reset
              </button>

              <button
                type="button"
                onClick={() => stocks.forEach((st) => simulatePriceUpdate(st.symbol))}
                className="px-4 py-3 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white transition-all flex items-center gap-2 text-sm font-medium shadow-lg"
                disabled={isUpdating}
                aria-busy={isUpdating}
              >
                <Zap className={`w-4 h-4 ${isUpdating ? 'animate-spin' : ''}`} />
                {isUpdating ? 'Updating...' : 'Update Prices'}
              </button>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 xl:grid-cols-4 gap-8">
          {/* Main Content */}
          <div className="xl:col-span-3">
            {viewMode === 'table' ? (
              <div className="bg-white/70 backdrop-blur-sm rounded-2xl shadow-lg border border-white/20 overflow-hidden">
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-slate-50/80 border-b border-slate-200/50">
                      <tr>
                        <th className="px-6 py-4 text-left">
                          <button onClick={() => handleSort('symbol')} className="flex items-center gap-2 text-xs font-semibold text-slate-600 uppercase tracking-wide hover:text-blue-600 transition-colors" type="button">
                            Symbol {getSortIcon('symbol')}
                          </button>
                        </th>
                        <th className="px-6 py-4 text-left text-xs font-semibold text-slate-600 uppercase tracking-wide">Company</th>
                        <th className="px-6 py-4 text-right">
                          <button onClick={() => handleSort('price')} className="flex items-center gap-2 text-xs font-semibold text-slate-600 uppercase tracking-wide hover:text-blue-600 transition-colors" type="button">
                            Price {getSortIcon('price')}
                          </button>
                        </th>
                        <th className="px-6 py-4 text-right">
                          <button onClick={() => handleSort('change')} className="flex items-center gap-2 text-xs font-semibold text-slate-600 uppercase tracking-wide hover:text-blue-600 transition-colors" type="button">
                            Change {getSortIcon('change')}
                          </button>
                        </th>
                        <th className="px-6 py-4 text-right text-xs font-semibold text-slate-600 uppercase tracking-wide">Volume</th>
                        <th className="px-6 py-4 text-center text-xs font-semibold text-slate-600 uppercase tracking-wide">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filtered.map((stock, index) => (
                        <tr key={stock.symbol} className="border-b border-slate-200/30 hover:bg-blue-50/50 transition-colors group">
                          <td className="px-6 py-4">
                            <div className="flex items-center gap-3">
                              <button
                                type="button"
                                onClick={() => toggleWatchlist(stock.symbol)}
                                aria-pressed={watchlist.includes(stock.symbol)}
                                aria-label={watchlist.includes(stock.symbol) ? `Remove ${stock.symbol} from watchlist` : `Add ${stock.symbol} to watchlist`}
                                className={`p-1 rounded transition-colors ${watchlist.includes(stock.symbol) ? 'text-yellow-500 hover:text-yellow-600' : 'text-slate-300 hover:text-yellow-500'}`}
                              >
                                <Star className="w-4 h-4" />
                              </button>
                              <span className="font-bold text-slate-900">{stock.symbol}</span>
                            </div>
                          </td>
                          <td className="px-6 py-4">
                            <div className="text-slate-700 font-medium">{stock.name}</div>
                            <div className="text-xs text-slate-500">Market Cap: {stock.marketCap}</div>
                          </td>
                          <td className="px-6 py-4 text-right">
                            <div className="font-bold text-slate-900">{formatCurrency(stock.price)}</div>
                          </td>
                          <td className="px-6 py-4 text-right">
                            <div className={`flex items-center justify-end gap-1 font-semibold ${stock.change >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                              {stock.change >= 0 ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                              {stock.change >= 0 ? '+' : ''}{formatNumber(stock.change, 1)}%
                            </div>
                          </td>
                          <td className="px-6 py-4 text-right text-slate-600">{stock.volume}</td>
                          <td className="px-6 py-4">
                            <div className="flex justify-center">
                              <button onClick={() => openBuy(stock)} className="px-4 py-2 bg-gradient-to-r from-green-600 to-green-700 hover:from-green-700 hover:to-green-800 text-white rounded-lg transition-all transform hover:scale-105 shadow-lg text-sm font-medium" type="button">
                                Buy Demo
                              </button>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {filtered.length === 0 && (
                  <div className="p-12 text-center">
                    <Search className="w-12 h-12 text-slate-300 mx-auto mb-4" />
                    <p className="text-slate-500 text-lg">No stocks match your search</p>
                    <p className="text-slate-400 text-sm">Try searching for different keywords</p>
                  </div>
                )}
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {filtered.map((stock, index) => (
                  <div key={stock.symbol} className="bg-white/70 backdrop-blur-sm rounded-2xl shadow-lg border border-white/20 p-6 hover:shadow-xl transition-all transform hover:-translate-y-1">
                    <div className="flex items-start justify-between mb-4">
                      <div>
                        <h3 className="font-bold text-slate-900 text-lg">{stock.symbol}</h3>
                        <p className="text-slate-600 text-sm">{stock.name}</p>
                      </div>
                      <button type="button" onClick={() => toggleWatchlist(stock.symbol)} aria-pressed={watchlist.includes(stock.symbol)} aria-label={watchlist.includes(stock.symbol) ? `Remove ${stock.symbol} from watchlist` : `Add ${stock.symbol} to watchlist`} className={`p-2 rounded-lg transition-colors ${watchlist.includes(stock.symbol) ? 'text-yellow-500 bg-yellow-50' : 'text-slate-300 hover:text-yellow-500'}`}>
                        <Star className="w-5 h-5" />
                      </button>
                    </div>

                    <div className="mb-4">
                      <div className="text-2xl font-bold text-slate-900 mb-2">{formatCurrency(stock.price)}</div>
                      <div className={`flex items-center gap-2 font-semibold ${stock.change >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {stock.change >= 0 ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                        {stock.change >= 0 ? '+' : ''}{formatNumber(stock.change, 1)}%
                      </div>
                    </div>

                    <div className="flex justify-between text-sm text-slate-500 mb-4">
                      <span>Vol: {stock.volume}</span>
                      <span>Cap: {stock.marketCap}</span>
                    </div>

                    <button onClick={() => openBuy(stock)} className="w-full px-4 py-3 bg-gradient-to-r from-green-600 to-green-700 hover:from-green-700 hover:to-green-800 text-white rounded-xl transition-all transform hover:scale-105 shadow-lg font-medium" type="button">
                      Buy Demo
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Sidebar */}
          <aside className="space-y-6">
            <div className="bg-white/70 backdrop-blur-sm rounded-2xl shadow-lg border border-white/20 p-6">
              <div className="flex items-center gap-2 mb-4">
                <Star className="w-5 h-5 text-blue-600" />
                <h3 className="font-bold text-slate-900">Watchlist</h3>
              </div>
              <div className="space-y-3">
                {stocks.filter((s) => watchlist.includes(s.symbol)).slice(0, 5).map((stock) => (
                  <div key={stock.symbol} className="flex items-center justify-between p-3 bg-slate-50 rounded-xl">
                    <div>
                      <div className="font-semibold text-slate-900">{stock.symbol}</div>
                      <div className="text-xs text-slate-500">{stock.name.length > 20 ? stock.name.substring(0, 20) + '...' : stock.name}</div>
                    </div>
                    <div className="text-right">
                      <div className="font-semibold">{formatCurrency(stock.price)}</div>
                      <div className={`text-xs flex items-center gap-1 ${stock.change >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                        {stock.change >= 0 ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                        {stock.change >= 0 ? '+' : ''}{formatNumber(stock.change, 1)}%
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white/70 backdrop-blur-sm rounded-2xl shadow-lg border border-white/20 p-6">
              <h3 className="font-bold text-slate-900 mb-4">Market Overview</h3>
              <div className="space-y-4">
                <div className="flex justify-between">
                  <span className="text-slate-600">Active Stocks</span>
                  <span className="font-semibold">{stocks.length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-600">Gainers</span>
                  <span className="font-semibold text-green-600">{stocks.filter((s) => s.change > 0).length}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-600">Losers</span>
                  <span className="font-semibold text-red-600">{stocks.filter((s) => s.change < 0).length}</span>
                </div>
              </div>
            </div>

            <div className="bg-gradient-to-br from-blue-600 to-purple-600 rounded-2xl shadow-lg p-6 text-white">
              <h3 className="font-bold mb-2">Chart Placeholder</h3>
              <div className="h-32 rounded-xl bg-white/20 flex items-center justify-center">
                <Activity className="w-8 h-8 text-white/60" />
              </div>
              <p className="text-sm text-white/80 mt-3">Interactive charts coming soon</p>
            </div>
          </aside>
        </div>

        {/* Enhanced Modal */}
        {showModal && selected && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 animate-in fade-in duration-200">
            <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={() => setShowModal(false)} />
            <div className="relative max-w-lg w-full bg-white rounded-3xl shadow-2xl p-8 z-10 animate-in slide-in-from-bottom-4 duration-300">
              <div className="flex items-center justify-between mb-6">
                <h4 className="text-2xl font-bold text-slate-900">Place Demo Order</h4>
                <button onClick={() => setShowModal(false)} className="p-2 rounded-full hover:bg-slate-100 transition-colors" type="button" aria-label="Close">
                  <X className="w-5 h-5" />
                </button>
              </div>

              <div className="bg-gradient-to-br from-blue-50 to-purple-50 rounded-2xl p-6 mb-6">
                <div className="flex items-center justify-between mb-2">
                  <h5 className="font-bold text-slate-900 text-lg">{selected.symbol}</h5>
                  <div className={`flex items-center gap-1 font-semibold ${selected.change >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    {selected.change >= 0 ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                    {selected.change >= 0 ? '+' : ''}{formatNumber(selected.change, 1)}%
                  </div>
                </div>
                <p className="text-slate-600 mb-3">{selected.name}</p>
                <div className="text-3xl font-bold text-slate-900">{formatCurrency(selected.price)}</div>
              </div>

              <div className="grid grid-cols-2 gap-4 mb-6">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-2">Order Type</label>
                  <select className="w-full rounded-xl border border-slate-200 p-3 focus:ring-2 focus:ring-blue-500 focus:border-blue-500">
                    <option>Market Order</option>
                    <option>Limit Order</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-2">Quantity</label>
                  <input
                    type="number"
                    min={1}
                    value={qty}
                    onChange={(e) => setQty(Number(e.target.value))}
                    className="w-full rounded-xl border border-slate-200 p-3 focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                    aria-label="Quantity"
                  />
                </div>
              </div>

              <div className="bg-slate-50 rounded-2xl p-4 mb-6">
                <div className="flex justify-between items-center">
                  <span className="text-slate-600">Total Value</span>
                  <span className="text-2xl font-bold text-slate-900">{formatCurrency(selected.price * Number(qty))}</span>
                </div>
              </div>

              <div className="flex gap-3">
                <button onClick={() => setShowModal(false)} className="flex-1 px-6 py-3 rounded-xl bg-slate-100 hover:bg-slate-200 font-medium transition-colors" type="button">Cancel</button>
                <button onClick={confirmBuy} className="flex-1 px-6 py-3 rounded-xl bg-gradient-to-r from-green-600 to-green-700 hover:from-green-700 hover:to-green-800 text-white font-medium transition-all transform hover:scale-105 shadow-lg flex items-center justify-center gap-2" type="button">
                  <DollarSign className="w-5 h-5" />
                  Place Order
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
