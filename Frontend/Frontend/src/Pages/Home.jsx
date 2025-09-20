// src/pages/Home.jsx
import { Link } from "react-router-dom";
import { useEffect, useRef, useState, memo } from "react";
import { TrendingUp, Shield, BarChart3, Target, Play, ChevronRight } from "lucide-react";
import SmallLineChart from "../Components/SmallLineChart.jsx";
import { generateSampleData } from "../lib/sampleChartData.js";
import Layout from "../Components/Layout";

/* ---------- constants ---------- */
const FEATURES = [
  { icon: TrendingUp, title: "Real Market Data", description: "Practice with live-like prices and realistic trading scenarios." },
  { icon: Shield, title: "Risk-Free Learning", description: "Master strategies in a safe sandbox before real capital." },
  { icon: BarChart3, title: "Advanced Analytics", description: "Track P&L, win rate, and visualize trends over time." },
  { icon: Target, title: "Goal Setting", description: "Set targets, follow streaks, and compete on leaderboards." },
];

/* ---------- tiny components ---------- */
const Badge = memo(({ children }) => (
  <span className="inline-block px-4 py-2 rounded-full bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 text-sm font-medium">
    {children}
  </span>
));

const FeatureCard = memo(function FeatureCard({ icon: Icon, title, description }) {
  return (
    <article className="group p-6 rounded-2xl bg-slate-800/30 border border-slate-700/50 backdrop-blur-sm transition-all duration-300 hover:bg-slate-800/50 hover:border-indigo-500/30 hover:shadow-xl hover:shadow-indigo-500/10 hover:scale-[1.02]">
      <div className="flex items-center justify-center w-12 h-12 rounded-xl bg-indigo-500/20 text-indigo-400 mb-4 group-hover:bg-indigo-500/30 transition-all">
        <Icon className="w-6 h-6" aria-hidden="true" />
      </div>
      <h3 className="text-lg font-semibold text-white mb-2 group-hover:text-indigo-300">{title}</h3>
      <p className="text-slate-400 text-sm leading-relaxed">{description}</p>
    </article>
  );
});

const PriceTicker = memo(function PriceTicker({ symbol, price, delta }) {
  const positive = delta >= 0;
  return (
    <div className="flex items-center gap-4 mb-4" aria-live="polite">
      <h3 className="text-xl font-semibold text-white">{symbol}</h3>
      <div className="flex items-center gap-2">
        <span className="text-2xl font-bold text-white">
          {price.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
        </span>
        <span className={`text-sm font-medium ${positive ? "text-green-400" : "text-red-400"}`}>
          {positive ? "+" : ""}
          {delta.toFixed(2)}
        </span>
      </div>
    </div>
  );
});

const ChartStub = memo(function ChartStub() {
  return (
    <div className="relative h-80 rounded-2xl bg-gradient-to-br from-slate-800/50 to-slate-900/50 border border-slate-700/50 p-6 overflow-hidden">
      <div className="absolute inset-0 opacity-18 pointer-events-none" aria-hidden="true" />
      <div className="absolute inset-0 opacity-20 pointer-events-none" aria-hidden="true">
        {[...Array(6)].map((_, i) => (
          <div key={`h-${i}`} className="absolute w-full border-t border-slate-600" style={{ top: `${i * 20}%` }} />
        ))}
        {[...Array(8)].map((_, i) => (
          <div key={`v-${i}`} className="absolute h-full border-l border-slate-600" style={{ left: `${i * 12.5}%` }} />
        ))}
      </div>

      <svg className="absolute inset-0 w-full h-full" viewBox="0 0 400 300" role="img" aria-label="Price chart preview">
        <defs>
          <linearGradient id="priceGradient" x1="0%" y1="0%" x2="0%" y2="100%">
            <stop offset="0%" stopColor="rgb(99,102,241)" stopOpacity="0.9" />
            <stop offset="100%" stopColor="rgb(99,102,241)" stopOpacity="0" />
          </linearGradient>
        </defs>
        <path d="M0,200 Q50,150 100,180 T200,160 T300,140 T400,120" stroke="url(#priceGradient)" strokeWidth="3" fill="none" className="motion-safe:animate-pulse" />
        <path d="M0,200 Q50,150 100,180 T200,160 T300,140 T400,120 L400,300 L0,300 Z" fill="url(#priceGradient)" className="opacity-20" />
      </svg>

      <div className="absolute top-4 right-4 flex gap-2">
        <div className="px-3 py-1 rounded-lg bg-green-500/20 text-green-400 text-xs font-medium">BUY SIGNAL</div>
      </div>
    </div>
  );
});

/* ============================== PAGE ============================== */
export default function Home() {
  const [mounted, setMounted] = useState(false);
  const [price, setPrice] = useState(45234.67);
  const [delta, setDelta] = useState(0);
  const timerRef = useRef(null);

  useEffect(() => {
    setMounted(true);
    timerRef.current = setInterval(() => {
      const change = (Math.random() - 0.5) * 100;
      setPrice((p) => Math.max(40000, p + change));
      setDelta(change);
    }, 2000);
    return () => clearInterval(timerRef.current);
  }, []);

  return (
    <div className="relative min-h-screen overflow-hidden">
      {/* background - darker, pushed far back */}
      <div className="absolute inset-0 -z-20 bg-gradient-to-br from-slate-950 via-slate-900 to-black" aria-hidden="true" />

      {/* subtle decorative orbs (very low opacity so they don't wash text) */}
      <div className="absolute top-20 left-10 w-72 h-72 bg-indigo-500/6 rounded-full blur-3xl motion-safe:animate-pulse" aria-hidden="true" />
      <div className="absolute bottom-24 right-16 w-96 h-96 bg-pink-500/6 rounded-full blur-3xl motion-safe:animate-pulse" aria-hidden="true" />
      <div className="absolute top-1/2 left-1/2 w-56 h-56 -translate-x-1/2 -translate-y-1/2 bg-purple-500/4 rounded-full blur-3xl motion-safe:animate-pulse" aria-hidden="true" />

      <section className="relative z-10 min-h-[85vh] flex flex-col items-center justify-center px-6 py-20">
        {/* hero */}
        <div className={`text-center transition-all duration-700 ${mounted ? "opacity-100 translate-y-0" : "opacity-0 translate-y-6"}`}>
          <div className="mb-6">
            <Badge>🚀 Virtual Trading Platform</Badge>
          </div>

          <h1 className="text-5xl md:text-6xl lg:text-7xl font-black mb-6 leading-tight">
            <span className="bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent motion-safe:animate-pulse">
              Learn
            </span>
            <span className="text-white">Fin</span>
          </h1>

          <p className="text-lg md:text-xl text-slate-300 max-w-3xl mx-auto mb-10 leading-relaxed">
            Practice, predict, and perfect your strategy — <span className="text-indigo-400 font-semibold">risk-free</span>.
          </p>

          {/* CTAs */}
          <div className="flex flex-col sm:flex-row justify-center gap-4 md:gap-6 mb-16">
            <Link to="/register" className="group relative px-8 md:px-10 py-3.5 md:py-4 rounded-2xl bg-gradient-to-r from-indigo-500 to-purple-600 hover:from-indigo-400 hover:to-purple-500 text-white font-semibold text-base md:text-lg shadow-2xl transition-transform duration-200 hover:scale-105 focus:outline-none focus:ring-2 focus:ring-indigo-400/60">
              <span className="flex items-center justify-center gap-2">
                Start Trading Now
                <Play className="w-5 h-5 group-hover:translate-x-1 transition-transform" aria-hidden="true" />
              </span>
            </Link>

            <Link to="/about" className="group px-8 md:px-10 py-3.5 md:py-4 rounded-2xl border-2 border-slate-700 hover:border-indigo-500/50 bg-slate-800/30 hover:bg-slate-800/50 text-slate-200 font-semibold text-base md:text-lg backdrop-blur-sm transition-colors focus:outline-none focus:ring-2 focus:ring-indigo-400/40">
              <span className="flex items-center justify-center gap-2">
                Explore Features
                <ChevronRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" aria-hidden="true" />
              </span>
            </Link>
          </div>
        </div>

        {/* preview card */}
        <div className={`w-full max-w-6xl transition-all duration-700 ${mounted ? "opacity-100 translate-y-0" : "opacity-0 translate-y-6"}`}>
          <div className="relative">
            <div className="absolute -inset-0.5 bg-gradient-to-r from-indigo-600 to-pink-600 rounded-3xl blur opacity-20 motion-safe:animate-pulse" aria-hidden="true" />
            <div className="relative rounded-3xl border border-slate-800/50 bg-slate-900/60 backdrop-blur-xl shadow-2xl overflow-hidden">
              <header className="p-6 border-b border-slate-800/50 bg-slate-900/80">
                <div className="flex items-center justify-between">
                  <h2 className="text-xl md:text-2xl font-bold text-white">Trading Dashboard</h2>
                  <div className="flex items-center gap-4">
                    <div className="text-right">
                      <div className="text-xs md:text-sm text-slate-400">Portfolio Value</div>
                      <div className="text-lg md:text-2xl font-bold text-green-400">$50,000.00</div>
                    </div>
                    <span className="w-3 h-3 rounded-full bg-green-400 motion-safe:animate-pulse" aria-hidden="true" />
                  </div>
                </div>
              </header>

              <div className="p-6">
                <PriceTicker symbol="BTC/USD" price={price} delta={delta} />
                <ChartStub />
                <div className="flex gap-4 mt-6">
                  <button className="flex-1 py-3 rounded-xl bg-green-500/20 hover:bg-green-500/30 border border-green-500/50 text-green-400 font-semibold transition-colors">Buy Order</button>
                  <button className="flex-1 py-3 rounded-xl bg-red-500/20 hover:bg-red-500/30 border border-red-500/50 text-red-400 font-semibold transition-colors">Sell Order</button>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* features */}
        <section className={`w-full max-w-6xl mt-20 transition-all duration-700 ${mounted ? "opacity-100 translate-y-0" : "opacity-0 translate-y-6"}`}>
          <div className="text-center mb-10">
            <h2 className="text-3xl md:text-4xl font-bold text-white mb-3">Why Choose LearnFin?</h2>
            <p className="text-base md:text-lg text-slate-400">Everything you need to become a confident trader</p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {FEATURES.map((f) => (
              <FeatureCard key={f.title} icon={f.icon} title={f.title} description={f.description} />
            ))}
          </div>
        </section>
      </section>
    </div>
  );
}
