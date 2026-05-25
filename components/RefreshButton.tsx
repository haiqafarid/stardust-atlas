"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";

export default function RefreshButton() {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [lastSync, setLastSync] = useState<Date | null>(null);
  const [, startTransition] = useTransition();

  async function onClick() {
    if (busy) return;
    setBusy(true);
    try {
      const res = await fetch("/api/refresh", { cache: "no-store" });
      if (!res.ok) throw new Error(`refresh failed: ${res.status}`);
      startTransition(() => router.refresh());
      setLastSync(new Date());
    } catch (err) {
      console.error("[stardust] manual refresh failed", err);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex items-center gap-3">
      {lastSync && (
        <span className="text-xs text-space-100/50">
          Synced {lastSync.toLocaleTimeString()}
        </span>
      )}
      <button
        type="button"
        onClick={onClick}
        disabled={busy}
        aria-label="Refresh asteroid data from SBDB"
        className="inline-flex items-center gap-2 rounded-md border border-white/10 bg-space-900/60 px-3 py-2 text-xs font-medium text-space-100/80 backdrop-blur transition hover:border-stardust-400/40 hover:text-white disabled:opacity-50"
      >
        <svg
          xmlns="http://www.w3.org/2000/svg"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.8"
          strokeLinecap="round"
          strokeLinejoin="round"
          className={`h-4 w-4 ${busy ? "animate-spin" : ""}`}
          aria-hidden="true"
        >
          <path d="M16.023 9.348h4.992V4.355" />
          <path d="M2.985 14.652v4.992h4.992" />
          <path d="M19.835 9.348a8.25 8.25 0 0 0-13.803-3.7L2.985 8.83" />
          <path d="M4.165 14.652a8.25 8.25 0 0 0 13.803 3.7l3.047-3.182" />
        </svg>
        {busy ? "Syncing…" : "Sync"}
      </button>
    </div>
  );
}
