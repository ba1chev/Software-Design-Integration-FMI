interface SegmentedProps<T extends string | number> {
  options: { value: T; label: string }[];
  value: T;
  onChange: (value: T) => void;
  label: string;
}

// A few exclusive choices, e.g. 4 ч / 8 ч.
export default function Segmented<T extends string | number>({ options, value, onChange, label }: SegmentedProps<T>) {
  return (
    <div role="group" aria-label={label} className="flex rounded-xl bg-white/5 p-0.5 ring-1 ring-white/5">
      {options.map((option) => (
        <button
          key={option.value}
          type="button"
          onClick={() => onChange(option.value)}
          aria-pressed={value === option.value}
          className={`rounded-[10px] px-2.5 py-1 text-xs font-medium transition ${
            value === option.value ? "bg-amber text-night shadow-[0_0_16px_rgb(255_181_71/0.35)]" : "text-dim hover:text-ink"
          }`}
        >
          {option.label}
        </button>
      ))}
    </div>
  );
}
