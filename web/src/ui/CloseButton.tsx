// Back to the overview from a detail view.
export default function CloseButton({ onClick }: { onClick: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label="Затвори"
      className="grid size-8 shrink-0 place-items-center rounded-xl text-dim ring-1 ring-white/10 transition hover:bg-white/5 hover:text-ink"
    >
      <svg aria-hidden width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4">
        <path d="M6 6l12 12M18 6L6 18" />
      </svg>
    </button>
  );
}
