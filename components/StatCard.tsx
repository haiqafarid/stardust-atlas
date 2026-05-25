interface Props {
  label: string;
  value: string;
  sub?: string;
}

export default function StatCard({ label, value, sub }: Props) {
  return (
    <div className="rounded-xl border border-white/10 bg-space-900/60 p-4 backdrop-blur">
      <p className="text-[10px] font-semibold uppercase tracking-[0.18em] text-space-100/60">
        {label}
      </p>
      <p className="mt-2 text-2xl font-bold text-white">{value}</p>
      {sub && (
        <p className="mt-1 text-xs text-stardust-400">{sub}</p>
      )}
    </div>
  );
}
