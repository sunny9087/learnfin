import { Outlet } from "react-router-dom";

export default function PageShell() {
  return (
    // full width background already set globally; this centers content nicely
    <div className="w-full max-w-7xl mx-auto px-6 py-6">
      <Outlet />
    </div>
  );
}
