export function SidebarHeader() {
  return (
    <header className="flex items-center justify-between gap-2">
      <div className="flex items-center gap-3">
        <span className="inline-flex items-center justify-center w-9 h-9 rounded bg-light-primary text-light-on-primary shrink-0">
          <span className="material-symbols-outlined text-lg" aria-hidden="true">
            balance
          </span>
        </span>
        <div>
          <h1 className="font-headline text-base font-bold text-light-on-surface leading-tight">
            Contract Intelligence
          </h1>
          <p className="font-body text-xs text-light-on-surface-variant">
            Single-contract Q&amp;A workspace
          </p>
        </div>
      </div>
    </header>
  );
}
