import { useState } from "react";

import { api } from "../api/client";
import { formatClock, formatNumber, formatTemperature } from "../format";
import { useQuery } from "../hooks/useQuery";
import Eyebrow from "../ui/Eyebrow";
import Segmented from "../ui/Segmented";

const LENGTHS = [4, 8];

const day = new Intl.DateTimeFormat("bg-BG", { weekday: "short", day: "2-digit", month: "2-digit", timeZone: "Europe/Sofia" });

// ФИ9: the mildest working slots of the week for a
// planned repair, which cuts the heating.
export default function RepairWindows({ districts }: { districts: string[] }) {
  const [hours, setHours] = useState(8);
  const [district, setDistrict] = useState<string | null>(null);
  const windows = useQuery(() => api.repairWindows(hours, district), `${hours}:${district}`);

  return (
    <section className="space-y-2.5">
      <div className="flex items-center justify-between">
        <Eyebrow>Прозорци за ремонт</Eyebrow>
        <Segmented
          label="Продължителност"
          options={LENGTHS.map((length) => ({ value: length, label: `${length} ч` }))}
          value={hours}
          onChange={setHours}
        />
      </div>

      <select
        value={district ?? ""}
        onChange={(event) => setDistrict(event.target.value || null)}
        aria-label="Район"
        className="w-full rounded-xl bg-white/5 px-3 py-2 text-sm text-ink ring-1 ring-white/10 outline-none focus:ring-cyan/50"
      >
        <option value="">Цяла София</option>
        {districts.map((name) => (
          <option key={name} value={name}>
            {name}
          </option>
        ))}
      </select>

      {windows.data === null ? (
        <div className="tile h-24 animate-pulse" />
      ) : windows.data.length === 0 ? (
        <p className="text-xs text-dim">Няма прогноза за времето за следващите дни.</p>
      ) : (
        <ol className={`space-y-1 transition ${windows.loading ? "opacity-60" : ""}`}>
          {windows.data.map((window, index) => (
            <li
              key={window.starts_at}
              className={`flex items-center gap-3 rounded-2xl px-3 py-2 text-sm ${
                index === 0 ? "bg-cyan/10 ring-1 ring-cyan/25" : "bg-white/[0.035]"
              }`}
            >
              <span className={`w-4 text-right font-mono text-xs ${index === 0 ? "text-cyan" : "text-dim"}`}>
                {index + 1}
              </span>
              <span className="flex-1">
                {day.format(new Date(window.starts_at))}{" "}
                <span className="font-mono text-xs text-dim">
                  {formatClock(new Date(window.starts_at))}–{formatClock(new Date(window.ends_at))}
                </span>
                {window.conflicts.length > 0 && (
                  <span className="block text-[11px] text-amber">
                    по същото време:{" "}
                    {window.conflicts.length === 1 ? "1 планов ремонт" : `${window.conflicts.length} планови ремонта`}
                    {district ? " в района" : ""}
                  </span>
                )}
              </span>
              <span className="text-right">
                <span className="font-display text-sm font-semibold">{formatTemperature(window.temperature_c, "°")}</span>
                <span className="block text-[10px] text-faint">
                  {window.heating_needed ? `${formatNumber(Math.round(window.degree_hours))} °C·ч` : "без отопление"}
                </span>
              </span>
            </li>
          ))}
        </ol>
      )}
      <p className="text-[11px] leading-snug text-faint">
        Планов ремонт спира отоплението, затова най-подходящи са най-меките работни часове (8–18 ч) от прогнозата
        на Open-Meteo. °C·ч е колко топлина под 18 °C липсва на хората за прозореца. Отбелязани са плановите
        ремонти по същото време.
      </p>
    </section>
  );
}
