import { Asteroid } from "@/lib/types";

interface Props {
  asteroid: Asteroid | null;
}

interface Field {
  label: string;
  unit?: string;
  get: (a: Asteroid) => number | null;
  fmt?: (v: number) => string;
}

const FIELDS: Field[] = [
  { label: "Semi-major axis", unit: "AU", get: (a) => a.a, fmt: (v) => v.toFixed(6) },
  { label: "Eccentricity", get: (a) => a.e, fmt: (v) => v.toFixed(6) },
  { label: "Inclination", unit: "°", get: (a) => a.i, fmt: (v) => v.toFixed(4) },
  { label: "Long. ascending node Ω", unit: "°", get: (a) => a.om, fmt: (v) => v.toFixed(4) },
  { label: "Argument of perihelion ω", unit: "°", get: (a) => a.w, fmt: (v) => v.toFixed(4) },
  { label: "Mean anomaly M", unit: "°", get: (a) => a.ma, fmt: (v) => v.toFixed(4) },
  { label: "Epoch", unit: "JD", get: (a) => a.epoch, fmt: (v) => v.toString() },
  { label: "Absolute magnitude H", unit: "mag", get: (a) => a.H, fmt: (v) => v.toFixed(2) },
  { label: "Diameter", unit: "km", get: (a) => a.diameter, fmt: (v) => v.toLocaleString() },
];

export default function AsteroidDetail({ asteroid }: Props) {
  if (!asteroid) {
    return (
      <div className="flex h-full min-h-[300px] flex-col items-center justify-center rounded-xl border border-dashed border-white/10 bg-space-900/30 p-6 text-center text-sm text-space-100/50">
        <p className="text-2xl">✨</p>
        <p className="mt-2">
          Pick an asteroid from the table or the scatter plot to see its full orbital
          element set.
        </p>
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-white/10 bg-space-900/60 p-5 backdrop-blur">
      <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-nebula-400">
        Asteroid #{asteroid.id ?? "—"}
      </p>
      <h3 className="mt-1 text-2xl font-bold text-white">{asteroid.name}</h3>
      <p className="mt-1 font-mono text-xs text-space-100/50">
        {asteroid.designation || asteroid.full_name}
      </p>

      <dl className="mt-5 space-y-2.5 text-sm">
        {FIELDS.map((f) => {
          const v = f.get(asteroid);
          return (
            <div
              key={f.label}
              className="flex items-baseline justify-between gap-3 border-b border-white/5 pb-1.5 last:border-b-0"
            >
              <dt className="text-space-100/60">{f.label}</dt>
              <dd className="font-mono tabular-nums text-white">
                {v === null ? "—" : f.fmt ? f.fmt(v) : v}
                {f.unit && v !== null && (
                  <span className="ml-1 text-space-100/40">{f.unit}</span>
                )}
              </dd>
            </div>
          );
        })}
      </dl>

      <a
        href={`https://ssd.jpl.nasa.gov/tools/sbdb_lookup.html#/?sstr=${encodeURIComponent(
          asteroid.full_name
        )}`}
        target="_blank"
        rel="noreferrer"
        className="mt-5 inline-flex items-center gap-1 text-xs text-stardust-400 underline-offset-2 hover:underline"
      >
        Open in JPL SBDB Lookup →
      </a>
    </div>
  );
}
