import type { ReactNode } from "react";

import Icon from "../ui/Icon";

// A small link or button that downloads a report,
// in one style everywhere in the panel.
const STYLE =
  "inline-flex items-center gap-1 rounded-lg px-2 py-0.5 text-[11px] font-medium text-dim ring-1 ring-white/10 transition hover:bg-white/5 hover:text-ink";

export default function ExportLink({ href, onClick, children }: { href?: string; onClick?: () => void; children: ReactNode }) {
  const content = (
    <>
      <Icon name="download" size={12} />
      {children}
    </>
  );
  if (href) {
    return (
      <a href={href} download className={STYLE}>
        {content}
      </a>
    );
  }
  return (
    <button type="button" onClick={onClick} className={STYLE}>
      {content}
    </button>
  );
}
