import { loadAsteroids, computeStats } from "@/lib/data";
import Dashboard from "@/components/Dashboard";
import RefreshButton from "@/components/RefreshButton";

export default async function Home() {
  const dataset = await loadAsteroids();
  const stats = computeStats(dataset);

  return (
    <main className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <header className="mb-10 flex flex-col gap-6 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="mb-2 text-xs font-medium uppercase tracking-[0.2em] text-nebula-400">
            NASA / JPL Small-Body DataBase
          </p>
          <h1 className="text-4xl font-bold tracking-tight text-white sm:text-5xl">
            Stardust Atlas
          </h1>
          <p className="mt-3 max-w-2xl text-base text-space-100/80">
            An interactive atlas of {dataset.count} main-belt asteroids drifting between
            Mars and Jupiter. Filter, sort, and chart their orbits and sizes — data
            pulled from{" "}
            <a
              href="https://ssd-api.jpl.nasa.gov/doc/sbdb_query.html"
              target="_blank"
              rel="noreferrer"
              className="text-stardust-400 underline-offset-2 hover:underline"
            >
              NASA/JPL&rsquo;s SBDB Query API
            </a>
            .
          </p>
        </div>
        <RefreshButton />
      </header>

      <Dashboard dataset={dataset} stats={stats} />

      <footer className="mt-16 border-t border-white/5 pt-6 text-xs text-space-100/50">
        <p>
          Source: {dataset.source}. {dataset.count.toLocaleString()} of{" "}
          {dataset.total_available.toLocaleString()} main-belt asteroids shown
          (limit=200, sb-class=MBA).
        </p>
        <p className="mt-1">
          Built with Next.js · Deployed on Vercel ·{" "}
          <a
            href="https://github.com/haiqafarid/stardust-atlas"
            className="underline-offset-2 hover:underline"
          >
            View source
          </a>
        </p>
      </footer>
    </main>
  );
}
