import type { ReactNode } from "react";

// A small link or button that downloads a report,
// in one style everywhere in the panel.
const STYLE =
  "inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-[11px] font-medium text-slate-500 ring-1 ring-slate-200 hover:bg-slate-50 hover:text-slate-700";

export default function ExportLink({ href, onClick, children }: { href?: string; onClick?: () => void; children: ReactNode }) {
  if (href) {
    return (
      <a href={href} download className={STYLE}>
        ↓ {children}
      </a>
    );
  }
  return (
    <button type="button" onClick={onClick} className={STYLE}>
      ↓ {children}
    </button>
  );
}
