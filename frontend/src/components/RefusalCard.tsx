interface RefusalCardProps {
  question: string;
  answer: string;
  latencyMs: number | null;
}

export function RefusalCard({ question, answer, latencyMs }: RefusalCardProps) {
  return (
    <article
      role="status"
      className="bg-light-surface-container-lowest border border-light-error/40 rounded-md p-6 flex flex-col gap-3"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="inline-flex items-center gap-1.5 text-xs font-label font-bold text-light-on-error-container bg-light-error-container px-2.5 py-1 rounded-full">
          <span className="material-symbols-outlined text-sm" aria-hidden="true">
            info
          </span>
          Evidence Missing — Refused
        </span>
        {latencyMs !== null && (
          <span className="font-mono text-[11px] text-light-on-surface-variant tabular-nums">
            {Math.round(latencyMs)} ms
          </span>
        )}
      </div>

      <h2 className="font-headline text-base font-bold text-light-on-surface">{question}</h2>
      <p className="font-body text-sm font-bold text-light-error">{answer}</p>
      <p className="font-body text-xs text-light-on-surface-variant">
        The grounding gate did not find verifiable clause support for this question in the
        uploaded agreement, so no answer was fabricated.
      </p>
    </article>
  );
}
