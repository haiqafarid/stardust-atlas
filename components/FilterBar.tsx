"use client";

export interface Filters {
  query: string;
  minDiameter: number;
  maxDiameter: number;
  maxInc: number;
}

interface Props {
  filters: Filters;
  onChange: (f: Filters) => void;
  onReset: () => void;
  resultCount: number;
}

export default function FilterBar({ filters, onChange, onReset, resultCount }: Props) {
  function set<K extends keyof Filters>(key: K, value: Filters[K]) {
    onChange({ ...filters, [key]: value });
  }

  return (
    <section className="rounded-xl border border-white/10 bg-space-900/60 p-5 backdrop-blur">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <label className="flex flex-col gap-1">
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-space-100/60">
            Search by name
          </span>
          <input
            type="text"
            value={filters.query}
            placeholder="Ceres, Vesta, A852…"
            onChange={(e) => set("query", e.target.value)}
            className="rounded-md border border-white/10 bg-space-950/80 px-3 py-2 text-sm text-white placeholder:text-space-100/30 focus:border-nebula-400 focus:outline-none"
          />
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-space-100/60">
            Min diameter: {filters.minDiameter} km
          </span>
          <input
            type="range"
            min={0}
            max={1000}
            step={5}
            value={filters.minDiameter}
            onChange={(e) => set("minDiameter", Number(e.target.value))}
            className="accent-stardust-500"
          />
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-space-100/60">
            Max diameter: {filters.maxDiameter} km
          </span>
          <input
            type="range"
            min={0}
            max={1000}
            step={5}
            value={filters.maxDiameter}
            onChange={(e) => set("maxDiameter", Number(e.target.value))}
            className="accent-stardust-500"
          />
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-[10px] font-semibold uppercase tracking-[0.18em] text-space-100/60">
            Max inclination: {filters.maxInc.toFixed(0)}°
          </span>
          <input
            type="range"
            min={0}
            max={40}
            step={1}
            value={filters.maxInc}
            onChange={(e) => set("maxInc", Number(e.target.value))}
            className="accent-nebula-500"
          />
        </label>
      </div>

      <div className="mt-4 flex items-center justify-between">
        <p className="text-xs text-space-100/60">
          Showing <span className="font-semibold text-white">{resultCount}</span> asteroid
          {resultCount === 1 ? "" : "s"}
        </p>
        <button
          onClick={onReset}
          className="rounded-md border border-white/10 px-3 py-1.5 text-xs text-space-100/80 hover:bg-white/5"
        >
          Reset filters
        </button>
      </div>
    </section>
  );
}
