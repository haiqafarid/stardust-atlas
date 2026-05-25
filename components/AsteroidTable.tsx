"use client";

import { Asteroid } from "@/lib/types";

export type SortKey = "id" | "name" | "a" | "e" | "i" | "H" | "diameter";
export type SortDir = "asc" | "desc";

interface Props {
  rows: Asteroid[];
  sortKey: SortKey;
  sortDir: SortDir;
  onSort: (key: SortKey) => void;
  selectedId: number | null;
  onSelect: (a: Asteroid) => void;
}

interface Col {
  key: SortKey;
  label: string;
  format: (a: Asteroid) => string;
  align?: "left" | "right";
  hint?: string;
}

const COLS: Col[] = [
  { key: "id", label: "#", format: (a) => a.id?.toString() ?? "—", align: "right" },
  { key: "name", label: "Name", format: (a) => a.name, align: "left" },
  {
    key: "a",
    label: "a (AU)",
    hint: "Semi-major axis",
    format: (a) => (a.a !== null ? a.a.toFixed(3) : "—"),
    align: "right",
  },
  {
    key: "e",
    label: "e",
    hint: "Eccentricity",
    format: (a) => (a.e !== null ? a.e.toFixed(3) : "—"),
    align: "right",
  },
  {
    key: "i",
    label: "i (°)",
    hint: "Inclination",
    format: (a) => (a.i !== null ? a.i.toFixed(2) : "—"),
    align: "right",
  },
  {
    key: "H",
    label: "H",
    hint: "Absolute magnitude",
    format: (a) => (a.H !== null ? a.H.toFixed(2) : "—"),
    align: "right",
  },
  {
    key: "diameter",
    label: "Ø (km)",
    hint: "Diameter",
    format: (a) =>
      a.diameter !== null ? a.diameter.toLocaleString(undefined, { maximumFractionDigits: 1 }) : "—",
    align: "right",
  },
];

export default function AsteroidTable({
  rows,
  sortKey,
  sortDir,
  onSort,
  selectedId,
  onSelect,
}: Props) {
  return (
    <div className="overflow-hidden rounded-xl border border-white/10 bg-space-900/60 backdrop-blur">
      <div className="max-h-[560px] overflow-auto">
        <table className="w-full text-sm">
          <thead className="sticky top-0 z-10 bg-space-950/95 text-left">
            <tr>
              {COLS.map((col) => (
                <th
                  key={col.key}
                  scope="col"
                  title={col.hint}
                  onClick={() => onSort(col.key)}
                  className={`cursor-pointer select-none px-3 py-2 text-[10px] font-semibold uppercase tracking-[0.14em] text-space-100/60 hover:text-white ${
                    col.align === "right" ? "text-right" : "text-left"
                  }`}
                >
                  <span className="inline-flex items-center gap-1">
                    {col.label}
                    {sortKey === col.key && (
                      <span className="text-stardust-400">
                        {sortDir === "asc" ? "▲" : "▼"}
                      </span>
                    )}
                  </span>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 && (
              <tr>
                <td
                  colSpan={COLS.length}
                  className="px-3 py-10 text-center text-sm text-space-100/50"
                >
                  No asteroids match these filters. Try widening the range.
                </td>
              </tr>
            )}
            {rows.map((a) => {
              const isSel = selectedId !== null && a.id === selectedId;
              return (
                <tr
                  key={`${a.id}-${a.designation}`}
                  onClick={() => onSelect(a)}
                  className={`row-hover cursor-pointer border-t border-white/5 ${
                    isSel ? "bg-nebula-500/15" : ""
                  }`}
                >
                  {COLS.map((col) => (
                    <td
                      key={col.key}
                      className={`px-3 py-2 tabular-nums ${
                        col.align === "right" ? "text-right" : "text-left"
                      } ${col.key === "name" ? "font-medium text-white" : "text-space-100/80"}`}
                    >
                      {col.format(a)}
                    </td>
                  ))}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
