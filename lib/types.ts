export interface Asteroid {
  id: number | null;
  name: string;
  designation: string;
  full_name: string;
  /** Semi-major axis (AU) */
  a: number | null;
  /** Eccentricity (dimensionless) */
  e: number | null;
  /** Inclination to the ecliptic (deg) */
  i: number | null;
  /** Longitude of ascending node Ω (deg) */
  om: number | null;
  /** Argument of perihelion ω (deg) */
  w: number | null;
  /** Mean anomaly M (deg) */
  ma: number | null;
  /** Epoch (Julian date) */
  epoch: number | null;
  /** Absolute magnitude H (mag) */
  H: number | null;
  /** Estimated diameter (km) */
  diameter: number | null;
}

export interface AsteroidDataset {
  source: string;
  fetched_fields: string[];
  count: number;
  total_available: number;
  asteroids: Asteroid[];
}

export interface DatasetStats {
  count: number;
  largestName: string;
  largestDiameter: number;
  smallestName: string;
  smallestDiameter: number;
  meanA: number;
  meanE: number;
  meanI: number;
}
