import type { UploadResponse } from "../types/contract";

interface ContractMetadataCardProps {
  contract: UploadResponse | null;
}

export function ContractMetadataCard({ contract }: ContractMetadataCardProps) {
  if (!contract) {
    return (
      <section
        aria-label="No contract loaded"
        className="bg-light-surface-container-lowest border border-light-outline-variant rounded-md p-4 text-xs text-light-on-surface-variant"
      >
        No contract indexed yet. Upload a PDF above to start reviewing clauses.
      </section>
    );
  }

  return (
    <section
      aria-label="Loaded contract metadata"
      className="bg-light-surface-container-lowest border border-light-outline-variant rounded-md p-4 flex flex-col gap-3"
    >
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2.5 min-w-0">
          <span
            className="material-symbols-outlined text-xl text-light-primary shrink-0"
            aria-hidden="true"
          >
            description
          </span>
          <div className="min-w-0">
            <p className="font-label text-sm font-bold text-light-on-surface break-all">
              {contract.filename}
            </p>
            <p className="font-mono text-[11px] text-light-on-surface-variant">
              ID: {contract.contract_id}
            </p>
          </div>
        </div>
        <span
          role="status"
          aria-label="Contract indexed"
          className="inline-block w-2.5 h-2.5 rounded-full bg-light-tertiary shrink-0"
        />
      </div>

      <div className="grid grid-cols-2 gap-2.5 pt-2.5 border-t border-light-outline-variant">
        <div className="bg-light-surface-container-low rounded p-2.5">
          <p className="font-label text-[11px] text-light-on-surface-variant">Pages</p>
          <p className="font-mono text-sm font-semibold text-light-on-surface tabular-nums">
            {contract.page_count} {contract.page_count === 1 ? "page" : "pages"}
          </p>
        </div>
        <div className="bg-light-surface-container-low rounded p-2.5">
          <p className="font-label text-[11px] text-light-on-surface-variant">Indexed chunks</p>
          <p className="font-mono text-sm font-semibold text-light-on-surface tabular-nums">
            {contract.chunk_count} chunks
          </p>
        </div>
      </div>

      {contract.empty_pages.length > 0 && (
        <p className="text-[11px] text-light-secondary bg-light-surface-container-low rounded px-2.5 py-1.5">
          Note: {contract.empty_pages.length} page(s) had minimal selectable text (pages{" "}
          {contract.empty_pages.join(", ")}).
        </p>
      )}
    </section>
  );
}
