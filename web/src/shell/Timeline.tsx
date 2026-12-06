import { formatNumber } from "../format";
import type { Replay } from "../hooks/useReplay";
import Icon from "../ui/Icon";

const weekday = new Intl.DateTimeFormat("bg-BG", { weekday: "short", timeZone: "Europe/Sofia" });
const momentFormat = new Intl.DateTimeFormat("bg-BG", {
  weekday: "short",
  day: "2-digit",
  month: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "Europe/Sofia"
});
const moment = (at: number) => momentFormat.format(at).replace(/\s?ч\.$/, "");

// The last week under the map: one bar per 4 hours,
// as tall as the people without heating then. Play
// runs it on the map like a film; the bars can be
// dragged through, or stepped with the arrow keys.
export default function Timeline({ replay }: { replay: Replay }) {
  const { frames, index, playing } = replay;
  const peak = Math.max(...frames.map((frame) => frame.residents), 1);
  const current = index === null ? null : frames[index];
  // One label a day, at the bar a day before the
  // last poll, two days before, and so on.
  const days = frames
    .map((frame, bar) => ({ frame, bar }))
    .filter(({ bar }) => (frames.length - 1 - bar) % 6 === 0);

  return (
    <section
      aria-label="Последните 7 дни"
      className="glass absolute right-5 bottom-5 left-[104px] z-10 flex h-[92px] items-center gap-5 rounded-[20px] px-5"
    >
      <button
        type="button"
        onClick={replay.toggle}
        disabled={frames.length === 0}
        aria-label={playing ? "Пауза" : "Пусни последните 7 дни"}
        className="grid size-12 shrink-0 place-items-center rounded-full bg-amber text-night shadow-[0_0_24px_rgb(255_181_71/0.45)] transition hover:scale-105 disabled:opacity-40"
      >
        <Icon name={playing ? "pause" : "play"} size={18} />
      </button>

      <div className="min-w-0 flex-1">
        {/* Each day sits over the bar of its moment,
            so a label and the bar under it agree. */}
        <div className="relative h-4 text-[11px] text-dim">
          {days.map(({ frame, bar }, day) => (
            <span
              key={frame.at}
              className={`absolute whitespace-nowrap ${day === days.length - 1 ? "-translate-x-full text-ink" : "-translate-x-1/2"}`}
              style={{ left: `${((bar + (day === days.length - 1 ? 1 : 0.5)) / frames.length) * 100}%` }}
            >
              {day === days.length - 1 ? "днес" : weekday.format(frame.at)}
            </span>
          ))}
        </div>
        <div className="relative mt-1.5 h-9">
          <div className="pointer-events-none flex h-full items-end gap-[3px]">
            {frames.map((frame, bar) => {
              const share = frame.residents / peak;
              const past = index === null || bar <= index;
              return (
                <div
                  key={frame.at}
                  className="flex-1 rounded-[3px] transition-[height,opacity] duration-300"
                  style={{
                    height: `${Math.max(8, share * 100)}%`,
                    opacity: past ? 1 : 0.25,
                    background:
                      bar === index
                        ? "#ffffff"
                        : share > 0.66
                          ? "linear-gradient(#ff4d8d, #ff7a45)"
                          : share > 0.33
                            ? "#ffb547"
                            : "rgb(255 181 71 / 0.45)",
                    boxShadow: bar === index ? "0 0 12px rgb(255 255 255 / 0.7)" : undefined
                  }}
                />
              );
            })}
          </div>
          {frames.length > 0 && (
            <input
              type="range"
              min={0}
              max={frames.length - 1}
              value={index ?? frames.length - 1}
              onChange={(event) => replay.seek(Number(event.target.value))}
              aria-label="Момент от последните 7 дни"
              aria-valuetext={current ? moment(current.at) : "сега"}
              className="absolute inset-0 h-full w-full cursor-pointer opacity-0"
            />
          )}
        </div>
      </div>

      <div className="w-48 shrink-0 text-xs leading-snug">
        {current ? (
          <>
            <div className="font-mono text-amber">{moment(current.at)}</div>
            <div className="text-mist">
              {formatNumber(current.residents)} души · {current.accidents} аварии
            </div>
            <button type="button" onClick={replay.live} className="mt-0.5 font-medium text-cyan hover:text-ink">
              ● Към живото състояние
            </button>
          </>
        ) : (
          <span className="text-mist">
            {frames.length ? "Пусни последните 7 дни като филм или плъзни по лентата" : "Историята се зарежда…"}
          </span>
        )}
      </div>
    </section>
  );
}
