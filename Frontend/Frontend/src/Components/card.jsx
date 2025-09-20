
import React from "react";

/**
 * Card: centered white card used for page sections.
 * Use <Card className="..."> to add custom spacing/styles.
 */
export default function Card({ children, className = "" }) {
  return (
    <div className="max-w-7xl mx-auto px-4">
      <div className={`bg-white rounded-2xl shadow-lg p-6 ${className}`}>
        {children}
      </div>
    </div>
  );
}
