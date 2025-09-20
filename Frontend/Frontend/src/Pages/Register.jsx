// src/pages/Register.jsx
import React, { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../lib/api";
import { useAuth } from "../context/AuthContext.jsx";

export default function Register() {
  const navigate = useNavigate();
  const auth = useAuth();

  const [form, setForm] = useState({ name: "", email: "", password: "", confirm: "" });
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);

    if (form.password !== form.confirm) {
      setError("Passwords do not match");
      return;
    }

    setLoading(true);
    try {
      // 🔹 Adjust to your backend route (maybe "/register" or "/signup")
      const res = await api.post("/auth/register", {
        name: form.name,
        email: form.email,
        password: form.password,
      });
      const data = res.data ?? res;

      const token = data.access_token || data.token;
      const user = data.user || { name: form.name, email: form.email };

      if (!token) throw new Error("No token returned by backend");

      localStorage.setItem("token", token);
      localStorage.setItem("user", JSON.stringify(user));

      if (auth?.login) auth.login({ user, token });
      else if (auth?.setUser) auth.setUser(user);

      navigate("/dashboard");
    } catch (err) {
      console.error("Register error:", err);
      setError(err.response?.data?.detail || err.message || "Registration failed");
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
        <h1 className="text-2xl font-bold">Create account</h1>
        <p className="text-slate-400 text-sm">Join LearnFin today 🚀</p>

        {error && <div className="bg-red-900/60 text-red-200 p-2 rounded text-sm">{error}</div>}

        {/* Name */}
        <input
          type="text"
          name="name"
          placeholder="Full Name"
          value={form.name}
          onChange={handleChange}
          className="w-full px-3 py-2 rounded-lg bg-slate-700 text-white border border-slate-600 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500"
          required
        />

        {/* Email */}
        <input
          type="email"
          name="email"
          placeholder="Email"
          value={form.email}
          onChange={handleChange}
          className="w-full px-3 py-2 rounded-lg bg-slate-700 text-white border border-slate-600 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500"
          required
        />

        {/* Password with toggle */}
        <div className="relative">
          <input
            type={showPassword ? "text" : "password"}
            name="password"
            placeholder="Password"
            value={form.password}
            onChange={handleChange}
            className="w-full px-3 py-2 rounded-lg bg-slate-700 text-white border border-slate-600 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500 pr-10"
            required
            minLength={6}
          />
          <button
            type="button"
            onClick={() => setShowPassword(!showPassword)}
            className="absolute right-3 top-2 text-slate-400 hover:text-white"
          >
            {showPassword ? "🙈" : "👁️"}
          </button>
        </div>

        {/* Confirm Password */}
        <input
          type={showPassword ? "text" : "password"}
          name="confirm"
          placeholder="Confirm Password"
          value={form.confirm}
          onChange={handleChange}
          className="w-full px-3 py-2 rounded-lg bg-slate-700 text-white border border-slate-600 placeholder-slate-400 focus:ring-2 focus:ring-indigo-500"
          required
        />

        {/* Submit */}
        <button
          type="submit"
          disabled={loading}
          className="w-full py-2 rounded-lg bg-indigo-600 hover:bg-indigo-700 font-semibold transition"
        >
          {loading ? "Creating…" : "Sign up"}
        </button>

        <p className="text-sm text-slate-400 text-center">
          Already have an account?{" "}
          <Link to="/login" className="text-indigo-400 hover:underline">
            Login
          </Link>
        </p>
      </form>
    </main>
  );
}
