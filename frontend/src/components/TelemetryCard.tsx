interface TelemetryCardProps {
  lastLatencyMs: number | null;
  checkedCount: number;
  totalCoreQuestions: number;
}

export function TelemetryCard({
  lastLatencyMs,
  checkedCount,
  totalCoreQuestions,
}: TelemetryCardProps) {
  const latencyLabel =
    lastLatencyMs === null
      ? "—"
      : lastLatencyMs >= 1000
        ? `${(lastLatencyMs / 1000).toFixed(2)}s`
        : `${Math.round(lastLatencyMs)}ms`;

  return (
    <section
      aria-label="Engine and session telemetry"
      className="bg-light-surface-container-lowest border border-light-outline-variant rounded-md p-4 flex flex-col gap-3"
    >
      <div className="flex items-center justify-between gap-2">
        <h2 className="font-label text-xs font-bold text-light-on-surface uppercase tracking-wide">
          Engine &amp; Session Telemetry
        </h2>
        <span
          className="material-symbols-outlined text-base text-light-tertiary"
          aria-hidden="true"
        >
          monitoring
        </span>
      </div>

      <div className="flex flex-col gap-2 pt-2.5 border-t border-light-outline-variant">
        <div className="flex flex-col gap-0.5">
          <span className="font-label text-[11px] text-light-on-surface-variant">
            Retrieval Pipeline
          </span>
          <span className="font-mono text-xs text-light-on-surface">
            Hybrid RRF + Cross-Ref
          </span>
        </div>
        <div className="flex flex-col gap-0.5">
          <span className="font-label text-[11px] text-light-on-surface-variant">
            Grounding Gate
          </span>
          <span className="font-mono text-xs text-light-tertiary font-semibold">
            Strict Citation Check: Active
          </span>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-2.5 pt-1">
        <div className="bg-light-surface-container-low rounded p-2.5">
          <p className="font-label text-[11px] text-light-on-surface-variant">
            Last Query Latency
          </p>
          <p className="font-mono text-sm font-semibold text-light-on-surface tabular-nums">
            {latencyLabel}
          </p>
        </div>
        <div className="bg-light-surface-container-low rounded p-2.5">
          <p className="font-label text-[11px] text-light-on-surface-variant">
            Questions Checked
          </p>
          <p className="font-mono text-sm font-semibold text-light-on-surface tabular-nums">
            {checkedCount} / {totalCoreQuestions}
          </p>
        </div>
      </div>
    </section>
  );
}
