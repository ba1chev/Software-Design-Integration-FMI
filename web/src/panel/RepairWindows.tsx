import { useState } from "react";

import { api } from "../api/client";
import { formatNumber, formatTemperature } from "../format";
import { useQuery } from "../hooks/useQuery";

const LENGTHS = [4, 8];

const day = new Intl.DateTimeFormat("bg-BG", { weekday: "short", day: "2-digit", month: "2-digit", timeZone: "Europe/Sofia" });
const time = new Intl.DateTimeFormat("bg-BG", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Sofia" });

// ФИ9: the mildest working slots of the week for a
// planned repair, which cuts the heating.
export default function RepairWindows({ districts }: { districts: string[] }) {
  const [hours, setHours] = useState(8);
  const [district, setDistrict] = useState<string | null>(null);
  const windows = useQuery(() => api.repairWindows(hours, district), `${hours}:${district}`);

  return (
    <section className="space-y-2 px-4 py-3">
      <div className="flex items-center justify-between">
        <h2 className="text-xs font-semibold uppercase tracking-wide text-slate-500">Прозорци за ремонт</h2>
        <div className="flex rounded-lg bg-slate-100 p-0.5">
          {LENGTHS.map((length) => (
            <button
              key={length}
              type="button"
              onClick={() => setHours(length)}
              aria-pressed={hours === length}
              className={`rounded-md px-2.5 py-0.5 text-xs font-medium ${
                hours === length ? "bg-white text-slate-900 shadow-sm" : "text-slate-500"
              }`}
            >
              {length} ч
            </button>
          ))}
        </div>
      </div>

      <select
        value={district ?? ""}
        onChange={(event) => setDistrict(event.target.value || null)}
        aria-label="Район"
        className="w-full rounded-lg bg-slate-100 px-2 py-1 text-sm"
      >
        <option value="">Цяла София</option>
        {districts.map((name) => (
          <option key={name} value={name}>
            {name}
          </option>
        ))}
      </select>

      {windows.data === null ? (
        <div className="h-20 animate-pulse rounded-xl bg-slate-100" />
      ) : windows.data.length === 0 ? (
        <p className="text-xs text-slate-500">Няма прогноза за времето за следващите дни.</p>
      ) : (
        <ol className={`divide-y divide-slate-100 rounded-xl ring-1 ring-slate-200/70 ${windows.loading ? "opacity-60" : ""}`}>
          {windows.data.map((window, index) => (
            <li key={window.starts_at} className="flex items-center gap-3 px-3 py-1.5 text-sm">
              <span className="w-4 text-right text-xs font-semibold text-amber-700">{index + 1}</span>
              <span className="flex-1">
                {day.format(new Date(window.starts_at))}{" "}
                <span className="tabular-nums text-slate-500">
                  {time.format(new Date(window.starts_at))}–{time.format(new Date(window.ends_at))}
                </span>
                {window.conflicts.length > 0 && (
                  <span className="block text-[11px] text-amber-700">
                    по същото време:{" "}
                    {window.conflicts.length === 1 ? "1 планов ремонт" : `${window.conflicts.length} планови ремонта`}
                    {district ? " в района" : ""}
                  </span>
                )}
              </span>
              <span className="text-right tabular-nums">
                {formatTemperature(window.temperature_c)}
                <span className="block text-[10px] text-slate-400">
                  {window.heating_needed ? `${formatNumber(Math.round(window.degree_hours))} °C·ч` : "без отопление"}
                </span>
              </span>
            </li>
          ))}
        </ol>
      )}
      <p className="text-[11px] leading-snug text-slate-500">
        Планов ремонт спира отоплението, затова най-подходящи са най-меките работни часове (8–18 ч) от прогнозата
        на Open-Meteo. °C·ч е колко топлина под 18 °C липсва на хората за прозореца. Отбелязани са плановите
        ремонти на картата по същото време.
      </p>
    </section>
  );
}
