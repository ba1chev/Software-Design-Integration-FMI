import type { ReactNode } from "react";

// The small spaced caps over a block of the panel.
export default function Eyebrow({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <div className={`text-[11px] font-medium uppercase tracking-[0.18em] text-dim ${className}`}>{children}</div>
  );
}
