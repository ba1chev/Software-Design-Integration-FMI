// Line icons of the rail and the panel, drawn on a
// 24 × 24 grid in the current text colour.
const PATHS = {
  monitor: "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l3 2",
  plan: "M4 19V9M10 19V5M16 19v-7M22 19H2",
  assistant: "M4 5h16v11H9l-5 4z",
  print: "M7 8V3h10v5M7 17H4v-7h16v7h-3M7 14h10v7H7z",
  search: "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4",
  play: "M7 4l13 8-13 8z",
  pause: "M7 4h3v16H7zM14 4h3v16h-3z",
  layers: "M12 3l9 5-9 5-9-5zM3 13l9 5 9-5",
  download: "M12 4v11M7 10l5 5 5-5M5 20h14",
  spark: "M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"
} as const;

export type IconName = keyof typeof PATHS;

const FILLED: IconName[] = ["play", "pause"];

export default function Icon({ name, size = 20 }: { name: IconName; size?: number }) {
  const filled = FILLED.includes(name);
  return (
    <svg
      aria-hidden
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill={filled ? "currentColor" : "none"}
      stroke={filled ? "none" : "currentColor"}
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d={PATHS[name]} />
    </svg>
  );
}
