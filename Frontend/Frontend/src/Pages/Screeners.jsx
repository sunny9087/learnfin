import { useState, useEffect, useMemo } from "react";
import Layout from "../Components/Layout";
import Card from "../Components/Card";
import Footer from "../Components/Footer";

export default function Screener() {
  const [query, setQuery] = useState("");
  const [sortBy, setSortBy] = useState("symbol");
  const [sortOrder, setSortOrder] = useState("asc");
  const [page, setPage] = useState(1);
  const pageSize = 5;

  const mockStocks = [
    { symbol: "INFY", price: 1620, change: 1.2, volume: 2450000, marketCap: "6.8L Cr", sector: "IT" },
    { symbol: "TCS", price: 3850, change: -0.8, volume: 1890000, marketCap: "14.2L Cr", sector: "IT" },
    { symbol: "RELIANCE", price: 2530, change: 0.5, volume: 3050000, marketCap: "17.1L Cr", sector: "Oil & Gas" },
    { symbol: "HDFCBANK", price: 1595, change: -1.1, volume: 4100000, marketCap: "12.1L Cr", sector: "Banking" },
    { symbol: "ICICIBANK", price: 970, change: 2.3, volume: 5200000, marketCap: "6.8L Cr", sector: "Banking" },
    { symbol: "SBIN", price: 645, change: -0.4, volume: 4600000, marketCap: "5.7L Cr", sector: "Banking" },
    { symbol: "ITC", price: 455, change: 0.7, volume: 3800000, marketCap: "5.6L Cr", sector: "FMCG" },
    { symbol: "AXISBANK", price: 1125, change: -0.9, volume: 3200000, marketCap: "3.4L Cr", sector: "Banking" },
  ];

  // Filter and sort
  const filtered = useMemo(() => {
    let data = mockStocks.filter(
      (s) =>
        s.symbol.toLowerCase().includes(query.toLowerCase()) ||
        s.sector.toLowerCase().includes(query.toLowerCase())
    );

    data.sort((a, b) => {
      const v1 = a[sortBy];
      const v2 = b[sortBy];
      if (typeof v1 === "string" && typeof v2 === "string") {
        return sortOrder === "asc" ? v1.localeCompare(v2) : v2.localeCompare(v1);
      }
      if (v1 < v2) return sortOrder === "asc" ? -1 : 1;
      if (v1 > v2) return sortOrder === "asc" ? 1 : -1;
      return 0;
    });
    return data;
  }, [query, sortBy, sortOrder]);

  const paginated = filtered.slice((page - 1) * pageSize, page * pageSize);
  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));

  // ✅ Correct: useEffect to reset page when query changes
  useEffect(() => {
    setPage(1);
  }, [query]);

  // Helpers
  const formatVolume = (volume) => {
    if (volume >= 10000000) return `${(volume / 10000000).toFixed(1)}Cr`;
    if (volume >= 100000) return `${(volume / 100000).toFixed(1)}L`;
    if (volume >= 1000) return `${(volume / 1000).toFixed(1)}K`;
    return volume.toLocaleString();
  };

  const getSortIcon = (key) => {
    if (sortBy !== key) return <span className="text-slate-400 ml-1">⇅</span>;
    return sortOrder === "asc" ? (
      <span className="text-blue-600 ml-1">▲</span>
    ) : (
      <span className="text-blue-600 ml-1">▼</span>
    );
  };

  const getChangeDisplay = (change) => {
    const isPositive = change >= 0;
    return (
      <div className="flex items-center justify-end">
        <span
          className={`font-semibold ${
            isPositive ? "text-green-600" : "text-red-600"
          }`}
        >
          {isPositive ? "+" : ""}
          {change}%
        </span>
        <span
          className={`ml-2 text-sm ${
            isPositive ? "text-green-500" : "text-red-500"
          }`}
        >
          {isPositive ? "📈" : "📉"}
        </span>
      </div>
    );
  };

  return (
    <Layout>
      <div className="space-y-6 px-4">
        {/* Header Card */}
        <Card>
          <div className="flex flex-col md:flex-row md:items-center md:justify-between">
            <div>
              <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-500 mb-2">
                📊 Indian Stock Screener
              </h1>
              <p className="text-slate-600">
                Real-time market data and analysis
              </p>
            </div>
            <div className="mt-4 md:mt-0 flex items-center space-x-4">
              <div className="bg-green-100 px-3 py-1 rounded-full text-green-800 text-sm font-medium">
                🟢 Market Open
              </div>
              <div className="text-sm text-slate-500">
                Last Updated: {new Date().toLocaleTimeString()}
              </div>
            </div>
          </div>
        </Card>

        {/* Controls Card */}
        <Card>
          <div className="flex flex-col md:flex-row md:items-center md:justify-between space-y-4 md:space-y-0">
            <div className="flex-1 max-w-md">
              <label className="block text-sm font-medium text-slate-700 mb-2">
                Search Stocks or Sectors
              </label>
              <div className="relative">
                <input
                  type="text"
                  placeholder="Try 'INFY', 'Banking', 'IT'..."
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  className="w-full pl-10 pr-4 py-3 border border-slate-200 rounded-lg focus:ring-2 focus:ring-blue-500 transition-all duration-200 bg-white"
                />
                <div className="absolute left-3 top-3.5 text-slate-400">🔍</div>
              </div>
            </div>

            <div className="flex items-center space-x-4 text-sm text-slate-600">
              <span className="bg-slate-100/60 px-3 py-2 rounded-lg">
                📈 Showing {filtered.length} stocks
              </span>
              {query && (
                <button
                  onClick={() => setQuery("")}
                  className="bg-red-50 text-red-600 px-3 py-2 rounded-lg hover:bg-red-100 transition-colors"
                >
                  Clear Filter
                </button>
              )}
            </div>
          </div>
        </Card>

        {/* Table Card */}
        <Card className="overflow-hidden">
          {filtered.length === 0 ? (
            <div className="text-center py-12">
              <div className="text-6xl mb-4">🔍</div>
              <h3 className="text-xl font-semibold text-slate-700 mb-2">
                No stocks found
              </h3>
              <p className="text-slate-500">
                Try adjusting your search criteria
              </p>
            </div>
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="bg-slate-50/60 border-b border-slate-200">
                      <th
                        className="p-4 text-left cursor-pointer font-semibold text-slate-700"
                        onClick={() => {
                          setSortBy("symbol");
                        }}
                      >
                        <div className="flex items-center">
                          Symbol {getSortIcon("symbol")}
                        </div>
                      </th>
                      <th
                        className="p-4 text-left cursor-pointer font-semibold text-slate-700"
                        onClick={() => {
                          setSortBy("sector");
                        }}
                      >
                        Sector {getSortIcon("sector")}
                      </th>
                      <th
                        className="p-4 text-right cursor-pointer font-semibold text-slate-700"
                        onClick={() => {
                          setSortBy("price");
                        }}
                      >
                        Last Price {getSortIcon("price")}
                      </th>
                      <th
                        className="p-4 text-right cursor-pointer font-semibold text-slate-700"
                        onClick={() => {
                          setSortBy("change");
                        }}
                      >
                        Change % {getSortIcon("change")}
                      </th>
                      <th
                        className="p-4 text-right font-semibold text-slate-700"
                        onClick={() => {
                          setSortBy("volume");
                        }}
                      >
                        Volume {getSortIcon("volume")}
                      </th>
                      <th className="p-4 text-right font-semibold text-slate-700">
                        Market Cap
                      </th>
                    </tr>
                  </thead>

                  <tbody>
                    {paginated.map((stock, idx) => (
                      <tr
                        key={idx}
                        className="border-b border-slate-100 hover:bg-slate-50 transition-colors"
                      >
                        <td className="p-4">
                          <div className="font-bold text-slate-800 text-lg">
                            {stock.symbol}
                          </div>
                        </td>
                        <td className="p-4">
                          <span className="inline-block bg-slate-100 text-slate-700 px-2 py-1 rounded-full text-xs font-medium">
                            {stock.sector}
                          </span>
                        </td>
                        <td className="p-4 text-right font-semibold text-slate-800">
                          ₹{stock.price.toLocaleString()}
                        </td>
                        <td className="p-4 text-right">
                          {getChangeDisplay(stock.change)}
                        </td>
                        <td className="p-4 text-right text-slate-600 font-medium">
                          {formatVolume(stock.volume)}
                        </td>
                        <td className="p-4 text-right text-slate-600 font-medium">
                          {stock.marketCap}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Pagination */}
              {totalPages > 1 && (
                <div className="mt-4 flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                  <div className="text-sm text-slate-600">
                    Showing {(page - 1) * pageSize + 1} to{" "}
                    {Math.min(page * pageSize, filtered.length)} of{" "}
                    {filtered.length} results
                  </div>

                  <div className="flex items-center justify-center space-x-2">
                    <button
                      disabled={page === 1}
                      onClick={() => setPage(1)}
                      className="px-3 py-2 text-sm bg-white border rounded-lg hover:bg-slate-50 disabled:opacity-50"
                    >
                      First
                    </button>
                    <button
                      disabled={page === 1}
                      onClick={() => setPage((p) => p - 1)}
                      className="px-4 py-2 bg-white border rounded-lg hover:bg-slate-50 disabled:opacity-50"
                    >
                      ← Prev
                    </button>

                    <div className="flex items-center space-x-1">
                      {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                        const start = Math.max(
                          1,
                          Math.min(page - 2, Math.max(1, totalPages - 4))
                        );
                        const pageNum = start + i;
                        if (pageNum <= totalPages) {
                          return (
                            <button
                              key={pageNum}
                              onClick={() => setPage(pageNum)}
                              className={`px-3 py-2 text-sm rounded-lg ${
                                page === pageNum
                                  ? "bg-blue-600 text-white"
                                  : "bg-white border hover:bg-slate-50"
                              }`}
                            >
                              {pageNum}
                            </button>
                          );
                        }
                        return null;
                      })}
                    </div>

                    <button
                      disabled={page === totalPages}
                      onClick={() => setPage((p) => p + 1)}
                      className="px-4 py-2 bg-white border rounded-lg hover:bg-slate-50 disabled:opacity-50"
                    >
                      Next →
                    </button>
                    <button
                      disabled={page === totalPages}
                      onClick={() => setPage(totalPages)}
                      className="px-3 py-2 text-sm bg-white border rounded-lg hover:bg-slate-50 disabled:opacity-50"
                    >
                      Last
                    </button>
                  </div>
                </div>
              )}
            </>
          )}
        </Card>
      </div>

      
    </Layout>
  );
}
