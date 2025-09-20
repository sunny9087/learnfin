// src/lib/sampleChartData.js
export function generateSampleData(points = 60, base = 45000) {
  const out = [];
  let v = base;
  for (let i = points - 1; i >= 0; i--) {
    const t = Date.now() - i * 60 * 1000; // minute ticks
    v = Math.max(1000, v + (Math.random() - 0.5) * 200);
    out.push({
      time: new Date(t).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      value: Math.round(v * 100) / 100,
    });
  }
  return out;
}
