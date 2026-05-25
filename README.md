# Stardust Atlas

> An interactive atlas of main-belt asteroids, powered by NASA/JPL's Small-Body Database.

Project #70177899 — JPL Solar System Bodies. Built with Next.js, deployed on Vercel.

[Live demo](https://stardust-atlas.vercel.app) · [Source on GitHub](https://github.com/haiqafarid/stardust-atlas)

---

## Features

- Searchable, sortable table of 200 main-belt asteroids — name, semi-major axis, eccentricity, inclination, absolute magnitude, diameter.
- Range filters for diameter and inclination, plus a name/designation search.
- Three live charts — size distribution, inclination distribution, and an *a* vs. *e* scatter you can click into.
- Detail panel for any selected asteroid with the full orbital element set (Ω, ω, M, epoch) and a deep-link to JPL's SBDB Lookup.
- Static, dark-themed, fully responsive. No cookies, no tracking pixels, no backend.

## Tech stack

- **Framework** — [Next.js 14](https://nextjs.org/) App Router + TypeScript
- **Styling** — [Tailwind CSS](https://tailwindcss.com/)
- **Charts** — [Recharts](https://recharts.org/)
- **Data pipeline** — Python (`scripts/build_data.py`) → static JSON in `/public`
- **Hosting** — Vercel (Hobby tier)
- **Observability** — Cloudflare Web Analytics, Sentry (Developer), BetterStack Uptime — all free tiers

## Quick start

```bash
git clone git@github.com:haiqafarid/stardust-atlas.git
cd stardust-atlas
npm install
npm run dev
# open http://localhost:3000
```

### Scripts

| Command | What it does |
| --- | --- |
| `npm run dev` | Start the dev server on port 3000 |
| `npm run build` | Build the production bundle |
| `npm start` | Run the production server (after `build`) |
| `npm run lint` | Lint the codebase |
| `npm run refresh-data` | Re-fetch asteroids from SBDB and rewrite `public/asteroids.{json,csv}` |

## Refreshing the data

The deployed site fetches asteroids directly from the SBDB Query API on the server, with a 7-day ISR cache tagged `sbdb-asteroids`. Three ways the cache invalidates:

1. **Scheduled** — a Vercel Cron (`vercel.json`) hits `/api/refresh` daily at 06:00 UTC.
2. **Manual** — the **Sync** button in the page header lets any user trigger a re-fetch on demand.
3. **Time-based** — the 7-day `revalidate` window expires naturally between refreshes, so even with no cron and no clicks, data eventually refreshes.

```
   ┌──────────────┐ ── daily 06:00 UTC ──▶ ┐
   │ Vercel Cron  │                        │
   └──────────────┘                        │
                                           ▼
   ┌──────────────┐ ── click Sync ───▶ ┌──────────────────┐ ── revalidateTag ──▶ cache
   │   browser    │                    │ /api/refresh     │
   └──────────────┘                    └──────────────────┘
                                           │
   next page load ──▶ app/page.tsx ──▶ fetch(SBDB) [cache miss] ──▶ fresh data
```

**Authorization on `/api/refresh`** — the route accepts both authenticated cron requests (`Authorization: Bearer ${CRON_SECRET}`, auto-injected by Vercel) and unauthenticated manual requests. The response includes `triggered_by: "cron" | "manual"` for audit logging. `revalidateTag` is idempotent and cheap, so there's no abuse vector worth gating against — if hammered, SBDB's own rate limit becomes the ceiling.

**Build-time fallback** — if SBDB is unreachable during a build, `lib/data.ts` falls back to the committed `public/asteroids.json` snapshot so the build never breaks on a transient upstream outage.

**Refreshing the committed snapshot locally** (for the build-time fallback):

```bash
npm run refresh-data
git add public/asteroids.json public/asteroids.csv
git commit -m "chore(data): refresh snapshot from SBDB"
git push
```

## Project structure

```
app/
  layout.tsx          Root layout + metadata
  page.tsx            Server component, loads data and renders the dashboard
  globals.css         Tailwind + starfield background
components/
  Dashboard.tsx       Client orchestrator (state, filters, sort)
  FilterBar.tsx       Search + range sliders
  AsteroidTable.tsx   Sortable table
  AsteroidDetail.tsx  Detail side-panel
  StatCard.tsx        Top-of-page stat card
  charts/
    SizeHistogram.tsx
    InclinationHistogram.tsx
    AvsEScatter.tsx
lib/
  types.ts            Asteroid + dataset types
  data.ts             Server-side data loader + stats
public/
  asteroids.json      Cleaned dataset (~76 KB, 200 rows)
  asteroids.csv       Same data, CSV convenience copy
scripts/
  build_data.py       Refresh public/asteroids.* from the SBDB API
  raw_sbdb.json       Cached raw API response (gitignored)
```

## Architecture

### Project context

| Dimension | Reality |
| --- | --- |
| Purpose | University coursework project — non-commercial, hobby-tier |
| Audience | 1,000+ visits/day as a design target (~30k/mo, ~9 GB/mo bandwidth) |
| Team | 2–3 contributors |
| Budget | $0/month — every tool stays free at the target traffic |

### Data flow

```
                ┌─────────────────────────────────────┐
                │  User's browser                      │
                │  Next.js client (React + Recharts)   │
                └──────────────────┬──────────────────┘
                                   │ GET /, /asteroids.json
                                   ▼
                ┌─────────────────────────────────────┐
                │  Vercel CDN                          │
                │  – pre-rendered HTML/JS/CSS          │
                │  – /asteroids.json (76 KB)           │
                └──────────────────▲──────────────────┘
                                   │ git push main → auto-deploy
                ┌─────────────────────────────────────┐
                │  GitHub  (CI: lint + build)          │
                └──────────────────▲──────────────────┘
                                   │ npm run refresh-data (manual)
                ┌─────────────────────────────────────┐
                │  NASA/JPL SBDB Query API             │
                └─────────────────────────────────────┘
```

At build time, the server component reads `public/asteroids.json` from disk and pre-renders the page to HTML. At runtime, the browser fetches that HTML plus a client bundle; filtering, sorting, and chart binning are pure in-memory operations on the 200-row array. No application API, no DB cold-start, no per-request cost — which is what lets the $0 budget hold at 1k+ visits/day.

### Key trade-offs

| Decision | Chosen | Why |
| --- | --- | --- |
| Storage | Static JSON in `/public` | 200 rows × ~76 KB is smaller than the React + Recharts client bundle — shipping it with the deploy is the cheapest option. |
| Filtering | Client-side `useMemo` | Sub-millisecond at 200 rows; zero serverless invocations. |
| Hosting | Vercel (Hobby) | Native Next.js support, zero-config, free per-PR previews. Hobby permits non-commercial use, which covers a coursework project. |
| Charts | Recharts | Smallest React-idiomatic bundle for the three chart shapes we need. |
| State | `useState` + `useMemo` | Lighter than Redux/Zustand for 200 rows and three filters. |

If the project ever pivots to commercial use or sustained bandwidth crosses 100 GB/mo, the documented fallback host is **Cloudflare Pages** (free, commercial-OK, unlimited bandwidth).

### Scaling path

| Tier | Trigger | Change |
| --- | --- | --- |
| **0 — Today** | — | Static site, 200 MBA asteroids, no backend. |
| **1 — Full MBA class (~1.3M)** | "200 rows feels like a toy" | Move dataset to a hosted DB, add `/api/asteroids` with pagination, charts read pre-aggregated histograms from `/api/stats`. |
| **2 — All small bodies** | Broader catalogue | Add `class` column + index; nightly cron via GitHub Actions to refresh. |
| **3 — 3D orbital view** | Static charts no longer telling the story | Add Three.js / react-three-fiber, compute heliocentric XYZ per frame, LOD-cull at scale. |
| **4 — Public API + users** | External dev interest | Real backend with rate limits + accounts; first tier that crosses out of $0. |

## Deployment

The project deploys to Vercel via GitHub auto-detect — no configuration required.

### One-time setup

1. Sign in to <https://vercel.com> with GitHub.
2. **Add New… → Project** → select `haiqafarid/stardust-atlas`. Grant repo access if prompted.
3. Vercel auto-detects Next.js. Leave the defaults — Framework Preset `Next.js`, Build Command `next build`, Output `.next`, Node.js 20.x, Install `npm install`.
4. No environment variables required.
5. Click **Deploy**.

You'll get a URL like `https://stardust-atlas.vercel.app`. Every push to `main` triggers a production redeploy; every PR gets its own preview URL.

### Smoke test (every deploy)

- [ ] Stats cards render at the top (Asteroids shown, Largest, Smallest, Mean *a*).
- [ ] Search for "Vesta" → table filters to 1 row.
- [ ] Move *Max inclination* slider to ~5° → table shrinks.
- [ ] Click a table row → detail panel populates on the right.
- [ ] All three charts render; the *a* vs. *e* scatter is clickable and selects a row.

### Troubleshooting

| Symptom | Fix |
| --- | --- |
| Build fails with `Cannot find module 'recharts'` | Check the package is in `package.json` under `dependencies`; commit `package-lock.json`. |
| `Module not found: Can't resolve '@/lib/types'` | Restore `"paths": { "@/*": ["./*"] }` in `tsconfig.json`. |
| Page renders but shows "No asteroids match these filters" | `public/asteroids.json` is missing or empty. Run `npm run refresh-data` and commit. |
| `refresh-data` script fails — SBDB unreachable | The script falls back to `scripts/raw_sbdb.json` if present. Otherwise fetch the URL from any browser and save the response there. |
| Deployed page is blank | Check the DevTools console — most likely a missing `"use client"` directive on a component using hooks. |
| Env var changes not reflected | Trigger a new deploy; env vars are baked in at build time, not hot-reloaded. |

## Contributing

The repo follows a small-team workflow appropriate for 2–3 contributors:

- `main` is protected — all changes go through a PR.
- Every PR requires one approval and a green CI run (lint + build).
- Feature branches use `feat/<name>` or `fix/<name>`.
- Vercel auto-publishes a preview URL on every PR — reviewers click it before approving.
- Architectural decisions get an ADR under `docs/adr/`. Format: title, context, decision, consequences.

The CI workflow (`.github/workflows/ci.yml`) is intentionally small:

```yaml
name: ci
on: [push, pull_request]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 20, cache: npm }
      - run: npm ci
      - run: npm run lint
      - run: npm run build
```

## Observability

All free tiers, sized for 1,000+ visits/day:

| Tool | Free tier | Used for |
| --- | --- | --- |
| Cloudflare Web Analytics | Unlimited, cookie-less | Traffic + Core Web Vitals |
| Sentry (Developer) | 5,000 errors/mo, source maps | Client-side JS errors with breadcrumbs |
| BetterStack Uptime | 10 monitors, 3-min checks | Synthetic uptime + email paging |

## References

- [NASA/JPL SBDB Query API](https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html)
- [Next.js docs](https://nextjs.org/docs)
- [Recharts](https://recharts.org/)
- [Vercel docs](https://vercel.com/docs)

## License

MIT. Code is released under the MIT License. Data is public domain via NASA/JPL.
