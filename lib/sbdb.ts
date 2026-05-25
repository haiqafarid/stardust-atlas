import "server-only";
import { Asteroid, AsteroidDataset } from "./types";

const SBDB_URL =
  "https://ssd-api.jpl.nasa.gov/sbdb_query.api" +
  "?fields=full_name,a,e,i,om,w,ma,epoch,H,diameter" +
  "&full-prec=true&limit=200&sb-class=MBA";

export const SBDB_CACHE_TAG = "sbdb-asteroids";

const REVALIDATE_SECONDS = 60 * 60 * 24 * 7;

const NAME_RE = /^\s*(\d+)\s+([A-Za-z][^()]*?)\s*\(([^)]+)\)\s*$/;

interface RawSBDBResponse {
  signature: { source: string; version: string };
  fields: string[];
  data: string[][];
  count: number;
}

function toFiniteNumber(x: string | null | undefined): number | null {
  if (x === null || x === undefined) return null;
  const n = parseFloat(x);
  return Number.isFinite(n) ? n : null;
}

function parseRow(row: string[]): Asteroid {
  const [full_name, a, e, i, om, w, ma, epoch, H, diameter] = row;
  const match = NAME_RE.exec(full_name);
  return {
    id: match ? parseInt(match[1], 10) : null,
    name: match ? match[2].trim() : full_name.trim(),
    designation: match ? match[3].trim() : "",
    full_name: full_name.trim(),
    a: toFiniteNumber(a),
    e: toFiniteNumber(e),
    i: toFiniteNumber(i),
    om: toFiniteNumber(om),
    w: toFiniteNumber(w),
    ma: toFiniteNumber(ma),
    epoch: toFiniteNumber(epoch),
    H: toFiniteNumber(H),
    diameter: toFiniteNumber(diameter),
  };
}

export async function fetchAsteroidsFromSBDB(): Promise<AsteroidDataset> {
  const res = await fetch(SBDB_URL, {
    next: { revalidate: REVALIDATE_SECONDS, tags: [SBDB_CACHE_TAG] },
  });
  if (!res.ok) {
    throw new Error(`SBDB fetch failed: ${res.status} ${res.statusText}`);
  }
  const raw = (await res.json()) as RawSBDBResponse;
  const asteroids = raw.data.map(parseRow);
  return {
    source: raw.signature.source,
    fetched_fields: raw.fields,
    count: asteroids.length,
    total_available: raw.count,
    asteroids,
  };
}
