import Icon, { type IconName } from "../ui/Icon";

export type Tab = "monitor" | "plan" | "assistant";

const TABS: { id: Tab; label: string; icon: IconName }[] = [
  { id: "monitor", label: "Наблюдение", icon: "monitor" },
  { id: "plan", label: "Сценарии", icon: "plan" },
  { id: "assistant", label: "AI асистент", icon: "assistant" }
];

interface NavRailProps {
  tab: Tab;
  onTab: (tab: Tab) => void;
  onPrint: () => void;
}

// The views as icons down the left edge, with their
// names on hover, and the printed report at the end.
export default function NavRail({ tab, onTab, onPrint }: NavRailProps) {
  return (
    <nav
      aria-label="Изгледи"
      className="glass absolute inset-y-5 left-5 z-20 flex w-16 flex-col items-center gap-3 rounded-[20px] py-4"
    >
      <div
        className="mb-2 grid size-9 place-items-center rounded-xl bg-linear-to-br from-amber to-neon text-night shadow-[0_0_24px_rgb(255_77_141/0.45)]"
        title="Цифров двойник на топлофикацията на София"
      >
        <svg aria-hidden width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 2c1 4 6 6.5 6 12a6 6 0 0 1-12 0c0-3 1.6-5 3.2-6.4.3 2 1.3 3.2 2.6 3.6C11 8 11 5 12 2z" />
        </svg>
      </div>
      {TABS.map((item) => (
        <RailButton
          key={item.id}
          label={item.label}
          icon={item.icon}
          active={tab === item.id}
          onClick={() => onTab(item.id)}
        />
      ))}
      <div className="mt-auto">
        <RailButton label="Отчет за печат или PDF" icon="print" active={false} onClick={onPrint} />
      </div>
    </nav>
  );
}

interface RailButtonProps {
  label: string;
  icon: IconName;
  active: boolean;
  onClick: () => void;
}

function RailButton({ label, icon, active, onClick }: RailButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={label}
      aria-current={active ? "page" : undefined}
      className={`group relative grid size-11 place-items-center rounded-2xl transition ${
        active
          ? "bg-cyan/15 text-cyan shadow-[inset_0_0_0_1px_rgb(59_227_255/0.3),0_0_20px_rgb(59_227_255/0.15)]"
          : "text-dim hover:bg-white/5 hover:text-ink"
      }`}
    >
      <Icon name={icon} />
      <span className="pointer-events-none absolute left-full ml-3 whitespace-nowrap rounded-lg bg-deep px-2.5 py-1 text-xs text-ink opacity-0 shadow-lg ring-1 ring-white/10 transition group-hover:opacity-100 group-focus-visible:opacity-100">
        {label}
      </span>
    </button>
  );
}
