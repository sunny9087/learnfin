// src/lib/api.js
import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000", // adjust if your FastAPI runs elsewhere
  timeout: 20000,
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },
});

// 🔹 Attach token automatically for every request
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 🔹 Optional: handle 401 responses globally
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // If unauthorized, clear token and optionally redirect to login
      localStorage.removeItem("token");
      // You could also dispatch a global event here
    }
    return Promise.reject(error);
  }
);

export default api;
