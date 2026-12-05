import { useState } from "react";

import { api } from "./api/client";
import { usePolling } from "./hooks/usePolling";
import type { LayerGroup } from "./map/mapLayers";
import TwinMap from "./map/TwinMap";
import LayerToggles from "./panel/LayerToggles";
import Legend from "./panel/Legend";
import OutageDetails from "./panel/OutageDetails";
import OutageList from "./panel/OutageList";
import SummaryCards from "./panel/SummaryCards";

// The collector reads toplo.bg every 15 minutes,
// so a minute is fresh enough for the screen.
const LIVE_MS = 60_000;
const SLOW_MS = 5 * 60_000;
const STATIC_MS = 60 * 60_000;

export default function App() {
  const summary = usePolling(api.summary, LIVE_MS);
  const outages = usePolling(api.outages, LIVE_MS);
  const districts = usePolling(api.districts, SLOW_MS);
  const network = usePolling(api.network, STATIC_MS);

  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [visible, setVisible] = useState<Record<LayerGroup, boolean>>({
    outages: true,
    districts: true,
    network: true
  });

  const selected = outages.data?.features.find((feature) => feature.properties.id === selectedId);
  const error = summary.error ?? outages.error;

  return (
    <div className="relative h-full overflow-hidden">
      <TwinMap
        outages={outages.data}
        districts={districts.data}
        network={network.data}
        visible={visible}
        selectedId={selectedId}
        onSelect={setSelectedId}
      />

      <aside className="absolute inset-y-3 left-3 flex w-[400px] flex-col overflow-hidden rounded-2xl bg-white/95 shadow-xl ring-1 ring-slate-200 backdrop-blur">
        <header className="border-b border-slate-100 px-4 pt-4 pb-3">
          <div className="text-[11px] font-semibold uppercase tracking-widest text-red-700">
            Цифров двойник
          </div>
          <h1 className="text-lg font-semibold leading-tight text-slate-900">
            Аварии в топлофикационната мрежа на София
          </h1>
          {error && (
            <div className="mt-2 rounded-lg bg-red-50 px-3 py-2 text-xs text-red-700">
              Няма връзка с Twin API. Показани са последните заредени данни.
            </div>
          )}
        </header>

        <div className="min-h-0 flex-1 overflow-y-auto">
          {selected ? (
            <OutageDetails outage={selected.properties} onClose={() => setSelectedId(null)} />
          ) : (
            <>
              <section className="space-y-3 px-4 py-3">
                {summary.data ? <SummaryCards summary={summary.data} /> : <Skeleton />}
                <LayerToggles
                  visible={visible}
                  onToggle={(group) => setVisible((value) => ({ ...value, [group]: !value[group] }))}
                />
              </section>
              <section className="border-t border-slate-100">
                <div className="flex items-baseline justify-between px-4 pt-3 pb-1">
                  <h2 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Прекъсвания
                  </h2>
                  <span className="text-xs text-slate-400">жители на ТЕЦ</span>
                </div>
                {outages.data && (
                  <OutageList outages={outages.data} selectedId={selectedId} onSelect={setSelectedId} />
                )}
              </section>
            </>
          )}
        </div>

        <footer className="border-t border-slate-100 px-4 py-2 text-[11px] text-slate-400">
          Данни: toplo.bg · Sofiaplan · Open-Meteo · НСИ 2011
        </footer>
      </aside>

      <div className="pointer-events-none absolute top-24 right-3">
        <Legend />
      </div>
    </div>
  );
}

function Skeleton() {
  return (
    <div className="grid animate-pulse grid-cols-2 gap-2">
      <div className="col-span-2 h-20 rounded-xl bg-slate-100" />
      <div className="h-20 rounded-xl bg-slate-100" />
      <div className="h-20 rounded-xl bg-slate-100" />
    </div>
  );
}
