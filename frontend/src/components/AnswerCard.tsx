import type { QueryResponse } from "../types/contract";
import { CitationList } from "./CitationList";

interface AnswerCardProps {
  response: QueryResponse;
}

export function AnswerCard({ response }: AnswerCardProps) {
  return (
    <article className="bg-light-surface-container-lowest border border-light-outline-variant rounded-md p-6 flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="inline-flex items-center gap-1.5 text-xs font-label font-bold text-light-tertiary bg-light-surface-container-low border border-light-outline-variant px-2.5 py-1 rounded-full">
          <span className="material-symbols-outlined text-sm" aria-hidden="true">
            verified
          </span>
          Grounded in Contract
        </span>
        {response.latency_ms !== null && (
          <span className="font-mono text-[11px] text-light-on-surface-variant tabular-nums">
            {Math.round(response.latency_ms)} ms
          </span>
        )}
      </div>

      <div className="flex flex-col gap-2">
        <h2 className="font-headline text-lg font-bold text-light-on-surface">
          {response.question}
        </h2>
        <p className="font-body text-base text-light-on-surface leading-relaxed">
          {response.answer}
        </p>
      </div>

      <CitationList citations={response.citations} />
    </article>
  );
}
