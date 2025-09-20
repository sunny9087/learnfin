import React from "react";

/**
 * Layout: top-level page wrapper.
 * Does not apply white backgrounds. Centers content and adds spacing.
 */
export default function Layout({ children }) {
  return (
    <div className="w-full min-h-screen py-8 px-4">
      <div className="max-w-7xl mx-auto">
        {children}
      </div>
    </div>
  );
}
