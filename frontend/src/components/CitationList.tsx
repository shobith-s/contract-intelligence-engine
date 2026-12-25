import type { Citation } from "../types/contract";

interface CitationListProps {
  citations: Citation[];
}

export function CitationList({ citations }: CitationListProps) {
  if (citations.length === 0) return null;

  return (
    <div className="flex flex-col gap-3 pt-4 border-t border-light-outline-variant">
      <h3 className="font-label text-xs font-bold text-light-on-surface-variant uppercase tracking-wide">
        Supporting Clauses ({citations.length})
      </h3>
      {citations.map((cite, idx) => (
        <blockquote
          key={`${cite.page_number}-${idx}`}
          className="bg-light-surface-container-low border-l-3 border-light-primary rounded-r p-3.5 flex flex-col gap-2"
        >
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-[11px] font-semibold bg-light-surface-container-lowest border border-light-outline-variant text-light-primary px-2 py-0.5 rounded">
              Page {cite.page_number}
            </span>
            {cite.section_title && (
              <span className="font-mono text-[11px] text-light-on-surface-variant">
                {cite.section_title}
              </span>
            )}
          </div>
          <p className="font-body text-sm text-light-on-surface leading-relaxed">
            &ldquo;{cite.clause_text}&rdquo;
          </p>
        </blockquote>
      ))}
    </div>
  );
}
