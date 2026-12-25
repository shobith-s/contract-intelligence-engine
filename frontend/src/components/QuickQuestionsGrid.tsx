import type { CoreQuestion } from "../types/contract";

interface QuickQuestionsGridProps {
  questions: CoreQuestion[];
  activeTopic: string | null;
  disabled: boolean;
  onSelect: (item: CoreQuestion) => void;
}

export function QuickQuestionsGrid({
  questions,
  activeTopic,
  disabled,
  onSelect,
}: QuickQuestionsGridProps) {
  return (
    <section aria-label="Core contract questions" className="flex flex-col gap-2.5">
      <div className="flex items-center justify-between">
        <h2 className="font-label text-xs font-bold text-light-on-surface uppercase tracking-wide">
          Core contract questions
        </h2>
        <span className="font-mono text-[11px] text-light-on-surface-variant tabular-nums">
          {questions.length} topics
        </span>
      </div>

      <div className="flex flex-wrap gap-2">
        {questions.map((item) => {
          const isActive = activeTopic === item.topic;
          return (
            <button
              key={item.topic}
              type="button"
              disabled={disabled}
              aria-pressed={isActive}
              onClick={() => onSelect(item)}
              className={`inline-flex items-center px-3 py-1.5 rounded-full border font-label text-xs font-semibold transition-colors cursor-pointer disabled:opacity-45 disabled:cursor-not-allowed ${
                isActive
                  ? "bg-light-primary border-light-primary text-light-on-primary"
                  : "bg-light-surface-container-lowest border-light-outline-variant text-light-on-surface hover:bg-light-surface-container hover:border-light-primary"
              }`}
            >
              {item.topic}
            </button>
          );
        })}
      </div>
    </section>
  );
}
