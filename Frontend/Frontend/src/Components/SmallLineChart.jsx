// src/Components/SmallLineChart.jsx
import React from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Area,
} from "recharts";

/**
 * Props:
 *  - data: array of { time: string, value: number }
 *  - height: number (px)
 *  - showArea: boolean
 */
export default function SmallLineChart({ data = [], height = 220, showArea = true }) {
  const tooltipFormatter = (value) =>
    typeof value === "number" ? value.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : value;

  return (
    <div className="w-full rounded-2xl bg-gradient-to-br from-slate-800/50 to-slate-900/50 border border-slate-700/50 p-2">
      <ResponsiveContainer width="100%" height={height}>
        <LineChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
          <CartesianGrid stroke="rgba(148,163,184,0.06)" vertical={false} />
          <XAxis
            dataKey="time"
            tick={{ fill: "rgba(203,213,225,0.6)", fontSize: 12 }}
            axisLine={false}
            tickLine={false}
            interval="preserveStartEnd"
            minTickGap={10}
          />
          <YAxis
            tick={{ fill: "rgba(203,213,225,0.6)", fontSize: 12 }}
            axisLine={false}
            tickLine={false}
            domain={["dataMin", "dataMax"]}
            width={80}
          />
          <Tooltip
            contentStyle={{ background: "#0f1724", border: "1px solid rgba(148,163,184,0.08)" }}
            labelStyle={{ color: "#cbd5e1" }}
            formatter={tooltipFormatter}
          />
          {showArea && (
            <Area
              type="monotone"
              dataKey="value"
              stroke="rgba(99,102,241,0.9)"
              fill="url(#grad1)"
              fillOpacity={0.18}
              isAnimationActive={false}
            />
          )}
          <defs>
            <linearGradient id="grad1" x1="0" x2="0" y1="0" y2="1">
              <stop offset="0%" stopColor="rgba(99,102,241,0.9)" stopOpacity="0.22" />
              <stop offset="100%" stopColor="rgba(99,102,241,0.9)" stopOpacity="0" />
            </linearGradient>
          </defs>
          <Line
            type="monotone"
            dataKey="value"
            stroke="rgba(99,102,241,0.95)"
            strokeWidth={2.2}
            dot={false}
            activeDot={{ r: 4, strokeWidth: 2 }}
            isAnimationActive={true}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
