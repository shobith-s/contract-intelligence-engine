interface EmptyWorkspaceStateProps {
  hasContract: boolean;
}

export function EmptyWorkspaceState({ hasContract }: EmptyWorkspaceStateProps) {
  return (
    <div className="bg-light-surface-container-lowest border border-light-outline-variant rounded-md p-8 text-center flex flex-col items-center gap-2">
      <span
        className="material-symbols-outlined text-3xl text-light-primary"
        aria-hidden="true"
      >
        {hasContract ? "manage_search" : "upload_file"}
      </span>
      <h2 className="font-headline text-lg font-bold text-light-on-surface">
        {hasContract ? "Ready to inspect clauses" : "Upload a commercial contract to begin"}
      </h2>
      <p className="font-body text-sm text-light-on-surface-variant max-w-md">
        {hasContract
          ? "Pick one of the 10 core questions on the left or type any plain-English question above."
          : "Drop a text-based PDF in the left sidebar. Answers always include verbatim clause citations or return 'Not found'."}
      </p>
    </div>
  );
}
