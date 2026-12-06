import type { OutageState } from "../api/types";
import { STATE_LABELS, STATE_STYLES } from "../labels";

export default function StateBadge({ state }: { state: OutageState }) {
  return (
    <span className={`rounded-full px-2 py-0.5 text-[11px] font-medium ring-1 ${STATE_STYLES[state]}`}>
      {STATE_LABELS[state]}
    </span>
  );
}
