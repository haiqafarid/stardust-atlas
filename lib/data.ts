import "server-only";
import fs from "fs";
import path from "path";
import { AsteroidDataset, DatasetStats } from "./types";

let cached: AsteroidDataset | null = null;

export function loadAsteroids(): AsteroidDataset {
  if (cached) return cached;
  const file = path.join(process.cwd(), "public", "asteroids.json");
  const raw = fs.readFileSync(file, "utf8");
  cached = JSON.parse(raw) as AsteroidDataset;
  return cached;
}

export function computeStats(ds: AsteroidDataset): DatasetStats {
  const withDiameter = ds.asteroids.filter(
    (a): a is typeof a & { diameter: number } => typeof a.diameter === "number"
  );

  const meanOf = (key: "a" | "e" | "i") => {
    const values = ds.asteroids
      .map((a) => a[key])
      .filter((v): v is number => v !== null);
    return values.length ? values.reduce((sum, v) => sum + v, 0) / values.length : 0;
  };

  if (withDiameter.length === 0) {
    return {
      count: ds.count,
      largestName: "—",
      largestDiameter: 0,
      smallestName: "—",
      smallestDiameter: 0,
      meanA: meanOf("a"),
      meanE: meanOf("e"),
      meanI: meanOf("i"),
    };
  }

  const largest = withDiameter.reduce((acc, x) =>
    x.diameter > acc.diameter ? x : acc
  );
  const smallest = withDiameter.reduce((acc, x) =>
    x.diameter < acc.diameter ? x : acc
  );

  return {
    count: ds.count,
    largestName: largest.name,
    largestDiameter: largest.diameter,
    smallestName: smallest.name,
    smallestDiameter: smallest.diameter,
    meanA: meanOf("a"),
    meanE: meanOf("e"),
    meanI: meanOf("i"),
  };
}
