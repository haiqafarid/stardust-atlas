"use client";

import {
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  ZAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Cell,
} from "recharts";
import { Asteroid } from "@/lib/types";

interface Props {
  asteroids: Asteroid[];
  selectedId: number | null;
  onPick: (a: Asteroid) => void;
}

interface Point {
  a: number;
  e: number;
  size: number;
  asteroid: Asteroid;
}

export default function AvsEScatter({ asteroids, selectedId, onPick }: Props) {
  const points: Point[] = asteroids
    .filter((x) => x.a !== null && x.e !== null)
    .map((x) => ({
      a: x.a as number,
      e: x.e as number,
      size: x.diameter ?? 20,
      asteroid: x,
    }));

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer>
        <ScatterChart margin={{ top: 8, right: 16, bottom: 16, left: 0 }}>
          <CartesianGrid stroke="rgba(255,255,255,0.05)" />
          <XAxis
            type="number"
            dataKey="a"
            name="a"
            unit=" AU"
            domain={[2.0, 3.3]}
            stroke="rgba(230,235,245,0.5)"
            fontSize={11}
            tickLine={false}
            axisLine={{ stroke: "rgba(255,255,255,0.1)" }}
            label={{
              value: "Semi-major axis (AU)",
              position: "insideBottom",
              offset: -4,
              fontSize: 10,
              fill: "rgba(230,235,245,0.4)",
            }}
          />
          <YAxis
            type="number"
            dataKey="e"
            name="e"
            domain={[0, 0.4]}
            stroke="rgba(230,235,245,0.5)"
            fontSize={11}
            tickLine={false}
            axisLine={{ stroke: "rgba(255,255,255,0.1)" }}
            label={{
              value: "Eccentricity",
              angle: -90,
              position: "insideLeft",
              offset: 12,
              fontSize: 10,
              fill: "rgba(230,235,245,0.4)",
            }}
          />
          <ZAxis type="number" dataKey="size" range={[20, 220]} />
          <Tooltip
            cursor={{ strokeDasharray: "3 3", stroke: "rgba(255,255,255,0.2)" }}
            contentStyle={{
              backgroundColor: "#05070f",
              border: "1px solid rgba(255,255,255,0.1)",
              borderRadius: 8,
              fontSize: 12,
            }}
            content={({ active, payload }) => {
              if (!active || !payload || !payload.length) return null;
              const p = payload[0].payload as Point;
              const ast = p.asteroid;
              return (
                <div className="rounded-md border border-white/10 bg-space-950/95 px-3 py-2 text-xs">
                  <p className="font-semibold text-stardust-400">
                    {ast.id} {ast.name}
                  </p>
                  <p className="mt-1 text-space-100/80">
                    a = {p.a.toFixed(3)} AU · e = {p.e.toFixed(3)}
                  </p>
                  {ast.diameter !== null && (
                    <p className="text-space-100/60">Ø {ast.diameter} km</p>
                  )}
                </div>
              );
            }}
          />
          <Scatter
            data={points}
            onClick={(p: any) => onPick(p.payload.asteroid)}
          >
            {points.map((p, idx) => (
              <Cell
                key={idx}
                fill={p.asteroid.id === selectedId ? "#fbbf24" : "#8b5cf6"}
                fillOpacity={p.asteroid.id === selectedId ? 1 : 0.55}
                stroke={p.asteroid.id === selectedId ? "#fbbf24" : "transparent"}
                strokeWidth={p.asteroid.id === selectedId ? 2 : 0}
              />
            ))}
          </Scatter>
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
}
