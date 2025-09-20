// src/pages/Login.jsx
import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../lib/api";
import { useAuth } from "../context/AuthContext.jsx";

export default function Login() {
  const navigate = useNavigate();
  const auth = useAuth();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      // 🔹 Adjust to your backend route (maybe "/login" or "/token")
      const res = await api.post("/auth/login", { email, password });
      const data = res.data ?? res;

      const token = data.access_token || data.token;
      const user = data.user || { email };

      if (!token) throw new Error("No token returned by backend");

      localStorage.setItem("token", token);
      localStorage.setItem("user", JSON.stringify(user));

      if (auth?.login) auth.login({ user, token });
      else if (auth?.setUser) auth.setUser(user);

      navigate("/dashboard");
    } catch (err) {
      console.error("Login error:", err);
      setError(err.response?.data?.detail || err.message || "Login failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen flex items-center justify-center bg-slate-900 text-white px-4">
      <form
        onSubmit={handleSubmit}
        className="bg-slate-800/90 border border-slate-700 p-6 rounded-xl shadow-lg w-full max-w-md space-y-5"
      >
        <h1 className="text-2xl font-bold">Sign in</h1>
        <p className="text-slate-400 text-sm">
          Welcome back to <span className="text-indigo-400 font-semibold">LearnFin</span>.
        </p>

        {error && <div className="bg-red-900/60 text-red-200 p-2 rounded text-sm">{error}</div>}

        {/* Email */}
        <input
          type="email"
          placeholder="Email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full px-3 py-2 rounded-lg bg-slate-700 text-white border border-slate-600 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500"
          required
        />

        {/* Password with show/hide */}
        <div className="relative">
          <input
            type={showPassword ? "text" : "password"}
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full px-3 py-2 rounded-lg bg-slate-700 text-white border border-slate-600 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500 pr-10"
            required
          />
          <button
            type="button"
            onClick={() => setShowPassword(!showPassword)}
            className="absolute right-3 top-2 text-slate-400 hover:text-white"
          >
            {showPassword ? "🙈" : "👁️"}
          </button>
        </div>

        {/* Submit */}
        <button
          type="submit"
          disabled={loading}
          className="w-full py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 font-semibold transition"
        >
          {loading ? "Signing in…" : "Sign in"}
        </button>

        <p className="text-sm text-slate-400 text-center">
          Don’t have an account?{" "}
          <Link to="/register" className="text-indigo-400 hover:underline">
            Register
          </Link>
        </p>
      </form>
    </main>
  );
}
