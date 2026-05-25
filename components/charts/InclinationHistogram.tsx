"use client";

import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { Asteroid } from "@/lib/types";

interface Props {
  asteroids: Asteroid[];
}

const BUCKETS: Array<{ label: string; min: number; max: number }> = [
  { label: "0–5°", min: 0, max: 5 },
  { label: "5–10°", min: 5, max: 10 },
  { label: "10–15°", min: 10, max: 15 },
  { label: "15–20°", min: 15, max: 20 },
  { label: "20–25°", min: 20, max: 25 },
  { label: "25°+", min: 25, max: Infinity },
];

export default function InclinationHistogram({ asteroids }: Props) {
  const data = BUCKETS.map((b) => ({
    range: b.label,
    count: asteroids.filter((a) => (a.i ?? 0) >= b.min && (a.i ?? 0) < b.max).length,
  }));

  return (
    <div className="h-64 w-full">
      <ResponsiveContainer>
        <BarChart data={data} margin={{ top: 8, right: 8, bottom: 8, left: 0 }}>
          <CartesianGrid stroke="rgba(255,255,255,0.05)" vertical={false} />
          <XAxis
            dataKey="range"
            stroke="rgba(230,235,245,0.5)"
            fontSize={11}
            tickLine={false}
            axisLine={{ stroke: "rgba(255,255,255,0.1)" }}
            label={{
              value: "Inclination",
              position: "insideBottom",
              offset: -2,
              fontSize: 10,
              fill: "rgba(230,235,245,0.4)",
            }}
          />
          <YAxis
            stroke="rgba(230,235,245,0.5)"
            fontSize={11}
            tickLine={false}
            axisLine={{ stroke: "rgba(255,255,255,0.1)" }}
            allowDecimals={false}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: "#05070f",
              border: "1px solid rgba(255,255,255,0.1)",
              borderRadius: 8,
              fontSize: 12,
            }}
            labelStyle={{ color: "#a78bfa" }}
            cursor={{ fill: "rgba(167,139,250,0.08)" }}
          />
          <Bar dataKey="count" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
