// src/App.jsx
import { Routes, Route } from "react-router-dom";

// Components (shared UI) — grouped & alphabetized
import Footer from "./Components/Footer.jsx";
import Navbar from "./Components/Navbar.jsx";
import PageShell from "./Components/PageShell.jsx";
import ProtectedRoute from "./Components/ProtectedRoute.jsx";

// Pages — grouped & alphabetized (Home kept at top for the root route)
import Home from "./pages/Home.jsx";
import About from "./pages/About.jsx";
import ApiTest from "./pages/ApiTest.jsx";
import Charts from "./pages/Charts.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Demo from "./pages/Demo.jsx";
import Login from "./pages/Login.jsx";
import NotFound from "./pages/NotFound.jsx";
import Prediction from "./pages/Prediction.jsx";
import Positions from "./pages/Positions.jsx";
import Register from "./pages/Register.jsx";
import Screeners from "./pages/Screeners.jsx";
import Summary from "./pages/Summary.jsx";

export default function App() {
  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100">
      {/* Top Navigation */}
      <Navbar />

      {/* Main Page Content */}
      <main className="flex-1 w-full">
        <Routes>
          {/* Home page (full-width) */}
          <Route path="/" element={<Home />} />

          {/* All other pages use the centered PageShell */}
          <Route element={<PageShell />}>
            {/* Protected dashboard */}
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <Dashboard />
                </ProtectedRoute>
              }
            />

            {/* Charts & analytics */}
            <Route path="/charts" element={<Charts />} />

            {/* Features and tools */}
            <Route path="/predictions" element={<Prediction />} />
            <Route path="/screeners" element={<Screeners />} />
            <Route path="/demo" element={<Demo />} />

            {/* Info & auth */}
            <Route path="/about" element={<About />} />
            <Route path="/positions" element={<Positions />} />
            <Route path="/summary" element={<Summary />} />
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />

            {/* Dev / debug */}
            <Route path="/apitest" element={<ApiTest />} />
          </Route>

          {/* Catch-all for 404 */}
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>

      {/* Global footer (dark background) */}
      <Footer />
    </div>
  );
}
