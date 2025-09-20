import React from "react";

export default function About() {
  return (
    <main className="relative bg-gradient-to-br from-gray-900 via-slate-900 to-black min-h-screen py-12 overflow-hidden">
      {/* Animated Background Elements */}
      <div className="absolute inset-0">
        {/* Large gradient orbs */}
        <div className="absolute top-0 left-0 w-[500px] h-[500px] bg-gradient-to-r from-purple-600/40 to-indigo-600/40 rounded-full blur-3xl animate-pulse"></div>
        <div className="absolute top-1/3 right-0 w-[400px] h-[400px] bg-gradient-to-r from-blue-600/35 to-cyan-600/35 rounded-full blur-3xl animate-pulse delay-1000"></div>
        <div className="absolute bottom-0 left-1/3 w-[600px] h-[600px] bg-gradient-to-r from-emerald-600/30 to-green-600/30 rounded-full blur-3xl animate-pulse delay-2000"></div>
        <div className="absolute bottom-1/4 right-1/4 w-[350px] h-[350px] bg-gradient-to-r from-red-600/35 to-pink-600/35 rounded-full blur-3xl animate-pulse delay-3000"></div>
        
        {/* Medium floating elements */}
        <div className="absolute top-1/4 left-1/2 w-32 h-32 bg-gradient-to-r from-yellow-500/50 to-amber-500/50 rounded-full blur-2xl animate-bounce delay-500"></div>
        <div className="absolute top-2/3 left-1/4 w-24 h-24 bg-gradient-to-r from-violet-500/50 to-purple-500/50 rounded-full blur-2xl animate-bounce delay-1500"></div>
        <div className="absolute top-1/2 right-1/3 w-28 h-28 bg-gradient-to-r from-teal-500/50 to-cyan-500/50 rounded-full blur-2xl animate-bounce delay-2500"></div>
        
        {/* Small sparkle particles */}
        <div className="absolute top-20 left-20 w-3 h-3 bg-yellow-400 rounded-full animate-ping delay-300"></div>
        <div className="absolute top-40 right-32 w-2 h-2 bg-pink-400 rounded-full animate-ping delay-700"></div>
        <div className="absolute bottom-32 left-40 w-4 h-4 bg-cyan-400 rounded-full animate-ping delay-1100"></div>
        <div className="absolute bottom-20 right-20 w-3 h-3 bg-violet-400 rounded-full animate-ping delay-1500"></div>
        <div className="absolute top-60 left-1/3 w-2 h-2 bg-emerald-400 rounded-full animate-ping delay-1900"></div>
        <div className="absolute bottom-40 right-1/2 w-3 h-3 bg-orange-400 rounded-full animate-ping delay-2300"></div>
        
        {/* Animated gradient waves */}
        <div className="absolute inset-0 bg-gradient-to-r from-transparent via-indigo-500/10 to-transparent transform skew-y-12 animate-pulse delay-4000"></div>
        <div className="absolute inset-0 bg-gradient-to-l from-transparent via-purple-500/8 to-transparent transform -skew-y-12 animate-pulse delay-5000"></div>
        
        {/* Dynamic grid pattern */}
        <div className="absolute inset-0 bg-[linear-gradient(rgba(139,92,246,0.1)_1px,transparent_1px),linear-gradient(90deg,rgba(139,92,246,0.1)_1px,transparent_1px)] bg-[size:60px_60px] opacity-30"></div>
        
        {/* Additional depth layers */}
        <div className="absolute top-1/2 left-1/4 w-40 h-40 bg-gradient-to-r from-rose-500/40 to-red-500/40 rounded-full blur-3xl animate-pulse delay-6000"></div>
        <div className="absolute bottom-1/3 right-1/5 w-36 h-36 bg-gradient-to-r from-indigo-500/45 to-blue-500/45 rounded-full blur-3xl animate-pulse delay-7000"></div>
      </div>
      <div className="relative max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
        {/* HERO */}
        <section className="relative overflow-hidden bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/10 p-8 lg:p-12">
          {/* Animated background elements */}
          <div className="absolute inset-0 bg-gradient-to-r from-indigo-500/10 to-purple-500/10 opacity-50"></div>
          <div className="absolute -top-4 -right-4 w-24 h-24 bg-gradient-to-br from-indigo-400/30 to-purple-400/30 rounded-full blur-xl"></div>
          <div className="absolute -bottom-8 -left-8 w-32 h-32 bg-gradient-to-br from-purple-400/20 to-pink-400/20 rounded-full blur-2xl"></div>
          
          <div className="relative lg:flex lg:items-center lg:gap-12">
            <div className="lg:flex-1">
              <div className="inline-flex items-center gap-2 bg-gradient-to-r from-indigo-500/20 to-purple-500/20 backdrop-blur-sm rounded-full px-4 py-2 mb-6 border border-white/10">
                <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                <span className="text-sm font-medium text-white/90">Live Trading Simulation</span>
              </div>
              
              <h1 className="text-4xl sm:text-6xl font-bold leading-tight bg-gradient-to-r from-white via-indigo-100 to-purple-100 bg-clip-text text-transparent mb-6">
                LearnFin
                <span className="block text-2xl sm:text-3xl font-normal text-white/80 mt-2">
                  Master trading without the risk
                </span>
              </h1>
              
              <p className="text-xl text-white/70 leading-relaxed mb-8 max-w-xl">
                Experience real market conditions in a safe simulated environment. Practice strategies, backtest ideas, and build confidence with actual market data—all without risking your capital.
              </p>

              <div className="flex flex-wrap gap-4">
                <a
                  href="/demo"
                  className="group inline-flex items-center justify-center px-8 py-4 rounded-2xl bg-gradient-to-r from-indigo-500 to-purple-600 text-white font-semibold shadow-2xl shadow-indigo-500/25 hover:shadow-indigo-500/40 hover:scale-105 transform transition-all duration-300"
                >
                  <span>Start Trading Demo</span>
                  <svg className="ml-2 w-5 h-5 group-hover:translate-x-1 transition-transform" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 7l5 5m0 0l-5 5m5-5H6"/>
                  </svg>
                </a>
                <a
                  href="/predictions"
                  className="inline-flex items-center justify-center px-8 py-4 rounded-2xl border border-white/20 text-white bg-white/5 backdrop-blur-sm hover:bg-white/10 transition-all duration-300 font-medium"
                >
                  Explore Features
                </a>
              </div>
            </div>

            <div className="mt-12 lg:mt-0 lg:w-96">
              {/* Enhanced portfolio card */}
              <div className="relative group">
                <div className="absolute inset-0 bg-gradient-to-r from-indigo-500/50 to-purple-500/50 rounded-2xl blur-xl group-hover:blur-2xl transition-all duration-300"></div>
                <div className="relative bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-xl border border-white/20 rounded-2xl p-8 shadow-2xl">
                  <div className="flex items-center gap-4 mb-6">
                    <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-indigo-400/30 to-purple-400/30 flex items-center justify-center backdrop-blur-sm border border-white/10">
                      <svg
                        className="w-8 h-8 text-white"
                        xmlns="http://www.w3.org/2000/svg"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                      >
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M16 8v8m-4-5v5m-4-2v2m-2 4h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                      </svg>
                    </div>
                    <div>
                      <p className="text-sm text-white/60">Simulated Portfolio</p>
                      <p className="text-2xl font-bold text-white">₹1,00,000+</p>
                      <p className="text-sm text-green-400">+12.5% this month</p>
                    </div>
                  </div>

                  <div className="space-y-4">
                    <FeaturePoint text="Advanced backtesting engine" />
                    <FeaturePoint text="Real-time market data feeds" />
                    <FeaturePoint text="Professional charting tools" />
                    <FeaturePoint text="Risk management analytics" />
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* FEATURES */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <Feature
            title="Real Market Data"
            desc="Practice with live market feeds and historical data. Experience authentic price movements and volatility patterns."
            icon={
              <svg className="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
              </svg>
            }
            color="from-blue-500 to-cyan-500"
          />
          <Feature
            title="Advanced Backtesting"
            desc="Validate strategies across years of historical data with comprehensive risk metrics and performance analytics."
            icon={
              <svg className="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
              </svg>
            }
            color="from-purple-500 to-pink-500"
          />
          <Feature
            title="Professional Charts"
            desc="TradingView integration with 50+ technical indicators, drawing tools, and customizable layouts."
            icon={
              <svg className="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M7 12l3-3 3 3 4-4M8 21l4-4 4 4M3 4h18M4 4h16v12a1 1 0 01-1 1H5a1 1 0 01-1-1V4z" />
              </svg>
            }
            color="from-green-500 to-emerald-500"
          />
        </section>

        {/* STATS + CTA */}
        <section className="relative overflow-hidden bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/10 p-8">
          <div className="absolute inset-0 bg-gradient-to-r from-indigo-500/5 to-purple-500/5"></div>
          <div className="relative flex flex-col lg:flex-row items-center justify-between gap-8">
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-6 flex-1">
              <Stat label="Active Users" value="25,400+" color="text-blue-400" />
              <Stat label="Backtests Run" value="142K+" color="text-purple-400" />
              <Stat label="Data Providers" value="8" color="text-green-400" />
              <Stat label="Trading Strategies" value="3,200+" color="text-yellow-400" />
            </div>

            <div className="flex-1 text-center lg:text-right">
              <h3 className="text-2xl font-bold text-white mb-2">Ready to master trading?</h3>
              <p className="text-white/70 mb-6 text-lg">Join thousands learning to trade smarter, not harder.</p>
              <a
                href="/auth/register"
                className="inline-flex items-center justify-center px-8 py-4 rounded-2xl bg-gradient-to-r from-indigo-500 to-purple-600 text-white font-semibold shadow-2xl shadow-indigo-500/25 hover:shadow-indigo-500/40 hover:scale-105 transform transition-all duration-300"
              >
                <span>Start Free Today</span>
                <svg className="ml-2 w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17 8l4 4m0 0l-4 4m4-4H3"/>
                </svg>
              </a>
            </div>
          </div>
        </section>

        {/* TEAM & TESTIMONIALS */}
        <section className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-8">
            <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/10 p-8">
              <h3 className="text-2xl font-bold text-white mb-3">Meet Our Team</h3>
              <p className="text-white/70 mb-8 text-lg">Passionate builders creating the future of trading education.</p>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
                <Person name="Santhosh Cheemala" role="Founder & CEO" featured={true} />
                <Person name="Ravi K." role="Lead Engineer" />
                <Person name="Meera S." role="Quant & Data" />
              </div>
            </div>

            <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/10 p-8">
              <h3 className="text-2xl font-bold text-white mb-6">What Traders Say</h3>
              <div className="relative">
                <div className="absolute -top-2 -left-2 text-6xl text-indigo-400/30 font-serif">"</div>
                <blockquote className="text-lg text-white/80 italic pl-8">
                  LearnFin transformed my trading journey. The backtesting engine revealed flaws in my strategies I never noticed. Now I trade with confidence and data-driven decisions.
                </blockquote>
                <div className="mt-4 flex items-center gap-4">
                  <div className="w-12 h-12 rounded-full bg-gradient-to-br from-indigo-400 to-purple-400"></div>
                  <div>
                    <p className="font-semibold text-white">Rajesh Sharma</p>
                    <p className="text-sm text-white/60">Independent Trader</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* FAQ */}
          <aside className="space-y-6">
            <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/10 p-8">
              <h4 className="text-xl font-bold text-white mb-6">Frequently Asked</h4>
              <div className="space-y-6">
                <FAQItem 
                  question="Is LearnFin completely free?"
                  answer="Core features including demo trading and basic backtesting are free forever. Premium plans unlock advanced analytics and professional tools."
                />
                <FAQItem 
                  question="Can I connect real brokers?"
                  answer="Coming soon! We're building secure integrations with major brokers to transition from simulation to live trading seamlessly."
                />
                <FAQItem 
                  question="How accurate is market data?"
                  answer="We use real market data with minimal delay from top-tier providers. Historical data spans 10+ years for comprehensive backtesting."
                />
              </div>
            </div>

            <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-xl rounded-3xl shadow-2xl border border-white/10 p-6">
              <h5 className="font-semibold text-white mb-4">Get in Touch</h5>
              <div className="space-y-3 text-white/70">
                <div className="flex items-center gap-3">
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 8l7.89 4.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"/>
                  </svg>
                  <span>support@learnfin.example</span>
                </div>
                <div className="flex items-center gap-3">
                  <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                    <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/>
                  </svg>
                  <span>@learnfin</span>
                </div>
              </div>
            </div>
          </aside>
        </section>

        {/* FOOTER */}
        <footer className="text-center text-white/50 py-8 border-t border-white/10">
          <p>© {new Date().getFullYear()} LearnFin — Empowering traders through education. All rights reserved.</p>
        </footer>
      </div>
    </main>
  );
}

/* ---------- Enhanced Components ---------- */

function FeaturePoint({ text }) {
  return (
    <div className="flex items-center gap-3">
      <div className="w-2 h-2 rounded-full bg-gradient-to-r from-indigo-400 to-purple-400"></div>
      <span className="text-white/80 text-sm">{text}</span>
    </div>
  );
}

function Feature({ title, desc, icon, color }) {
  return (
    <div className="group relative">
      <div className={`absolute inset-0 bg-gradient-to-r ${color} rounded-2xl blur-xl group-hover:blur-2xl transition-all duration-300 opacity-20`}></div>
      <div className="relative bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-xl rounded-2xl shadow-2xl border border-white/10 p-8 hover:border-white/20 transition-all duration-300">
        <div className="flex items-start gap-4">
          <div className={`w-14 h-14 rounded-2xl bg-gradient-to-br ${color} flex items-center justify-center text-white shadow-lg`}>
            {icon}
          </div>
          <div className="flex-1">
            <h4 className="text-xl font-semibold text-white mb-3">{title}</h4>
            <p className="text-white/70 leading-relaxed">{desc}</p>
          </div>
        </div>
      </div>
    </div>
  );
}

function Stat({ label, value, color }) {
  return (
    <div className="bg-gradient-to-br from-white/10 to-white/5 backdrop-blur-sm rounded-2xl p-6 text-center border border-white/10 hover:border-white/20 transition-all duration-300">
      <p className="text-white/60 text-sm mb-2">{label}</p>
      <p className={`text-3xl font-bold ${color}`}>{value}</p>
    </div>
  );
}

function Person({ name, role, featured = false }) {
  return (
    <div className="flex items-center gap-4 group">
      <div className={`w-16 h-16 rounded-2xl ${
        featured 
          ? 'bg-gradient-to-br from-indigo-400/50 to-purple-400/50 ring-2 ring-indigo-400/30' 
          : 'bg-gradient-to-br from-indigo-400/30 to-purple-400/30'
      } flex items-center justify-center backdrop-blur-sm border border-white/20 group-hover:scale-105 transition-transform duration-300`}>
        {featured ? (
          <svg className="w-8 h-8 text-yellow-400" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
          </svg>
        ) : (
          <svg className="w-8 h-8 text-white/80" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
          </svg>
        )}
      </div>
      <div>
        <div className={`font-semibold text-lg ${featured ? 'text-white' : 'text-white'}`}>
          {name}
          {featured && <span className="ml-2 text-yellow-400">★</span>}
        </div>
        <div className={`${featured ? 'text-indigo-300' : 'text-white/60'}`}>{role}</div>
      </div>
    </div>
  );
}

function FAQItem({ question, answer }) {
  return (
    <div className="group">
      <h6 className="font-semibold text-white mb-2 group-hover:text-indigo-300 transition-colors duration-200">{question}</h6>
      <p className="text-white/70 text-sm leading-relaxed">{answer}</p>
    </div>
  );
}
