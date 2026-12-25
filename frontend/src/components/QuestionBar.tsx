import type { FormEvent } from "react";

interface QuestionBarProps {
  question: string;
  disabled: boolean;
  isAsking: boolean;
  onChange: (value: string) => void;
  onSubmit: () => void;
}

export function QuestionBar({
  question,
  disabled,
  isAsking,
  onChange,
  onSubmit,
}: QuestionBarProps) {
  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (!disabled && !isAsking && question.trim()) {
      onSubmit();
    }
  };

  return (
    <section
      aria-label="Ask a question about this contract"
      className="bg-light-surface-container-lowest border border-light-outline-variant rounded-md p-4"
    >
      <form
        onSubmit={handleSubmit}
        className="flex flex-col sm:flex-row items-stretch sm:items-end gap-3"
      >
        <label className="flex-1 flex flex-col gap-1.5">
          <span className="font-label text-xs font-bold text-light-on-surface uppercase tracking-wide">
            Ask a plain-English question
          </span>
          <div className="relative flex items-center">
            <span
              aria-hidden="true"
              className="material-symbols-outlined absolute left-3 text-lg text-light-on-surface-variant pointer-events-none"
            >
              search
            </span>
            <input
              type="search"
              value={question}
              disabled={disabled}
              onChange={(e) => onChange(e.target.value)}
              placeholder={
                disabled
                  ? "Upload a PDF first to ask questions..."
                  : "Ask about liability caps, renewal notice, or assignment..."
              }
              className="w-full rounded bg-light-surface border border-light-outline-variant pl-10 pr-3 py-2 font-body text-sm text-light-on-surface placeholder:text-light-on-surface-variant focus:outline-none focus:border-light-primary focus:ring-1 focus:ring-light-primary disabled:opacity-50"
            />
          </div>
        </label>

        <button
          type="submit"
          disabled={disabled || isAsking || !question.trim()}
          className="inline-flex items-center justify-center gap-1.5 bg-light-primary text-light-on-primary px-5 py-2.5 rounded font-label text-sm font-bold transition-colors hover:bg-light-primary-container disabled:opacity-45 cursor-pointer disabled:cursor-not-allowed shrink-0"
        >
          {isAsking ? "Analyzing..." : "Ask Contract"}
        </button>
      </form>
    </section>
  );
}
