"use client";

import { useMemo, useState } from "react";
import { Asteroid, AsteroidDataset, DatasetStats } from "@/lib/types";
import StatCard from "./StatCard";
import FilterBar, { Filters } from "./FilterBar";
import AsteroidTable, { SortKey, SortDir } from "./AsteroidTable";
import AsteroidDetail from "./AsteroidDetail";
import SizeHistogram from "./charts/SizeHistogram";
import AvsEScatter from "./charts/AvsEScatter";
import InclinationHistogram from "./charts/InclinationHistogram";

interface Props {
  dataset: AsteroidDataset;
  stats: DatasetStats;
}

const DEFAULT_FILTERS: Filters = {
  query: "",
  minDiameter: 0,
  maxDiameter: 1000,
  maxInc: 40,
};

export default function Dashboard({ dataset, stats }: Props) {
  const [filters, setFilters] = useState<Filters>(DEFAULT_FILTERS);
  const [sortKey, setSortKey] = useState<SortKey>("id");
  const [sortDir, setSortDir] = useState<SortDir>("asc");
  const [selected, setSelected] = useState<Asteroid | null>(null);

  const filtered = useMemo(() => {
    const q = filters.query.trim().toLowerCase();
    return dataset.asteroids.filter((a) => {
      if (q && !a.name.toLowerCase().includes(q) && !a.designation.toLowerCase().includes(q)) {
        return false;
      }
      const d = a.diameter ?? 0;
      if (d < filters.minDiameter || d > filters.maxDiameter) return false;
      const i = a.i ?? 0;
      if (i > filters.maxInc) return false;
      return true;
    });
  }, [dataset.asteroids, filters]);

  const sorted = useMemo(() => {
    const copy = [...filtered];
    copy.sort((a, b) => {
      const av = (a[sortKey] ?? 0) as number | string;
      const bv = (b[sortKey] ?? 0) as number | string;
      if (typeof av === "number" && typeof bv === "number") {
        return sortDir === "asc" ? av - bv : bv - av;
      }
      const cmp = String(av).localeCompare(String(bv));
      return sortDir === "asc" ? cmp : -cmp;
    });
    return copy;
  }, [filtered, sortKey, sortDir]);

  function toggleSort(key: SortKey) {
    if (sortKey === key) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortKey(key);
      setSortDir("asc");
    }
  }

  return (
    <div className="space-y-8">
      <section className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <StatCard label="Asteroids shown" value={stats.count.toLocaleString()} />
        <StatCard
          label="Largest"
          value={`${stats.largestDiameter.toLocaleString()} km`}
          sub={stats.largestName}
        />
        <StatCard
          label="Smallest"
          value={`${stats.smallestDiameter.toFixed(1)} km`}
          sub={stats.smallestName}
        />
        <StatCard label="Mean a" value={`${stats.meanA.toFixed(2)} AU`} />
      </section>

      <FilterBar
        filters={filters}
        onChange={setFilters}
        onReset={() => setFilters(DEFAULT_FILTERS)}
        resultCount={sorted.length}
      />

      <section className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <AsteroidTable
            rows={sorted}
            sortKey={sortKey}
            sortDir={sortDir}
            onSort={toggleSort}
            selectedId={selected?.id ?? null}
            onSelect={setSelected}
          />
        </div>
        <div className="lg:col-span-1">
          <AsteroidDetail asteroid={selected} />
        </div>
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-white/10 bg-space-900/60 p-5 backdrop-blur">
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-space-100/70">
            Size distribution
          </h2>
          <SizeHistogram asteroids={filtered} />
        </div>
        <div className="rounded-xl border border-white/10 bg-space-900/60 p-5 backdrop-blur">
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-space-100/70">
            Inclination distribution
          </h2>
          <InclinationHistogram asteroids={filtered} />
        </div>
        <div className="rounded-xl border border-white/10 bg-space-900/60 p-5 backdrop-blur lg:col-span-2">
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-space-100/70">
            Semi-major axis vs. eccentricity
          </h2>
          <AvsEScatter
            asteroids={filtered}
            onPick={(a) => setSelected(a)}
            selectedId={selected?.id ?? null}
          />
        </div>
      </section>
    </div>
  );
}
