// src/Pages/Charts.jsx
import React, { useEffect, useRef } from "react";
import Chart from "chart.js/auto"; // <-- simpler, auto-registers everything

// Custom candlestick plugin (same as before)
const candlestickPlugin = {
  id: "candlestick",
  afterDatasetsDraw(chart) {
    const ctx = chart.ctx;
    const dataset = chart.data.datasets[0];
    const meta = chart.getDatasetMeta(0);

    meta.data.forEach((bar, index) => {
      const data = dataset.data[index];
      if (!data) return;

      const x = bar.x ?? 0;
      const scale = chart.scales.y;
      const openY = scale.getPixelForValue(data.open);
      const highY = scale.getPixelForValue(data.high);
      const lowY = scale.getPixelForValue(data.low);
      const closeY = scale.getPixelForValue(data.close);

      const isUp = data.close > data.open;
      const color = isUp ? "#16a34a" : "#ef4444";
      const bodyWidth = Math.max(6, Math.min(20, (chart.width / chart.data.labels.length) * 0.6));

      ctx.strokeStyle = color;
      ctx.fillStyle = color;
      ctx.lineWidth = 2;

      // wick
      ctx.beginPath();
      ctx.moveTo(x, highY);
      ctx.lineTo(x, lowY);
      ctx.stroke();

      // body
      const bodyHeight = Math.max(1, Math.abs(closeY - openY));
      const bodyY = Math.min(openY, closeY);

      if (isUp) {
        ctx.fillRect(x - bodyWidth / 2, bodyY, bodyWidth, bodyHeight);
      } else {
        ctx.strokeRect(x - bodyWidth / 2, bodyY, bodyWidth, bodyHeight);
      }
    });
  },
};

Chart.register(candlestickPlugin); // plugin registration

export default function Charts() {
  const chartRef = useRef(null);
  const chartInstance = useRef(null);

  useEffect(() => {
    if (!chartRef.current) return;
    const ctx = chartRef.current.getContext("2d");

    // destroy previous instance
    if (chartInstance.current) chartInstance.current.destroy();

    const candleData = [
      { time: "Sep 01", open: 100, high: 110, low: 95, close: 105 },
      { time: "Sep 02", open: 105, high: 112, low: 101, close: 107 },
      { time: "Sep 03", open: 107, high: 115, low: 103, close: 110 },
      { time: "Sep 04", open: 110, high: 120, low: 108, close: 115 },
      { time: "Sep 05", open: 115, high: 118, low: 112, close: 114 },
      { time: "Sep 06", open: 114, high: 119, low: 111, close: 116 },
      { time: "Sep 07", open: 116, high: 125, low: 113, close: 122 },
      { time: "Sep 08", open: 122, high: 128, low: 119, close: 125 },
      { time: "Sep 09", open: 125, high: 130, low: 121, close: 127 },
      { time: "Sep 10", open: 127, high: 132, low: 124, close: 129 },
    ];

    chartInstance.current = new Chart(ctx, {
      type: "bar",
      data: {
        labels: candleData.map((d) => d.time),
        datasets: [
          {
            label: "Price",
            data: candleData,
            backgroundColor: "transparent",
            borderColor: "transparent",
            parsing: { xAxisKey: "time", yAxisKey: "close" },
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: "rgba(15, 23, 42, 0.95)",
            titleColor: "#e2e8f0",
            bodyColor: "#e2e8f0",
            borderColor: "rgba(255, 255, 255, 0.1)",
            borderWidth: 1,
            callbacks: {
              title: (context) => `Date: ${context[0].label}`,
              label: (context) => {
                const d = context.raw;
                return [`Open: ${d.open}`, `High: ${d.high}`, `Low: ${d.low}`, `Close: ${d.close}`];
              },
            },
          },
        },
        scales: {
          x: {
            grid: { color: "rgba(255, 255, 255, 0.03)" },
            ticks: { color: "#94a3b8" },
            border: { color: "rgba(255, 255, 255, 0.06)" },
          },
          y: {
            beginAtZero: false,
            grid: { color: "rgba(255, 255, 255, 0.03)" },
            ticks: {
              color: "#94a3b8",
              callback: (v) => "$" + v,
            },
            border: { color: "rgba(255, 255, 255, 0.06)" },
          },
        },
      },
      plugins: [candlestickPlugin],
    });

    return () => {
      if (chartInstance.current) chartInstance.current.destroy();
    };
  }, []);

  return (
    <main className="p-6 min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      <div className="bg-slate-900/80 backdrop-blur rounded-xl p-6 border border-white/10 shadow-2xl">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-slate-100">Trading Chart</h2>
          <div className="flex items-center space-x-4 text-sm text-slate-400">
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-green-500 rounded" />
              <span>Bullish</span>
            </div>
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-red-500 rounded" />
              <span>Bearish</span>
            </div>
          </div>
        </div>

        <div className="relative">
          <canvas
            ref={chartRef}
            className="w-full h-[520px] rounded-lg"
            style={{ background: "linear-gradient(135deg, #0f172a 0%, #1e293b 100%)" }}
          />
        </div>

        <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
          <div className="bg-slate-800/50 p-3 rounded-lg">
            <div className="text-slate-400">Current Price</div>
            <div className="text-xl font-bold text-green-400">$129.00</div>
          </div>
          <div className="bg-slate-800/50 p-3 rounded-lg">
            <div className="text-slate-400">24h Change</div>
            <div className="text-xl font-bold text-green-400">+29.00 (+29%)</div>
          </div>
          <div className="bg-slate-800/50 p-3 rounded-lg">
            <div className="text-slate-400">24h High</div>
            <div className="text-xl font-bold text-slate-300">$132.00</div>
          </div>
          <div className="bg-slate-800/50 p-3 rounded-lg">
            <div className="text-slate-400">24h Low</div>
            <div className="text-xl font-bold text-slate-300">$95.00</div>
          </div>
        </div>
      </div>
    </main>
  );
}
