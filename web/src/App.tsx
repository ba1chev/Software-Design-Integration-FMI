import { useEffect, useMemo, useState } from "react";

import { api, exports } from "./api/client";
import type { Address, ChatTurn, PlanPieces, PlanRecommendation, Selection } from "./api/types";
import { formatDuration } from "./format";
import { usePolling } from "./hooks/usePolling";
import { useQuery } from "./hooks/useQuery";
import { useReplay } from "./hooks/useReplay";
import type { LayerGroup } from "./map/mapLayers";
import TwinMap from "./map/TwinMap";
import AddressDetails from "./panel/AddressDetails";
import AddressSearch from "./panel/AddressSearch";
import AssistantPanel from "./panel/AssistantPanel";
import ExportLink from "./panel/ExportLink";
import ForecastCard from "./panel/ForecastCard";
import OutageDetails from "./panel/OutageDetails";
import OutageList from "./panel/OutageList";
import PlanPanel from "./panel/PlanPanel";
import Report from "./panel/Report";
import RiskDetails from "./panel/RiskDetails";
import SummaryCards from "./panel/SummaryCards";
import LiveHeader from "./shell/LiveHeader";
import MapLayers from "./shell/MapLayers";
import NavRail, { type Tab } from "./shell/NavRail";
import Timeline from "./shell/Timeline";
import Eyebrow from "./ui/Eyebrow";

// The collector reads toplo.bg every 15 minutes,
// so a minute is fresh enough for the screen.
const LIVE_MS = 60_000;
const SLOW_MS = 5 * 60_000;
const STATIC_MS = 60 * 60_000;

const TITLES: Record<Tab, string> = {
  monitor: "Мрежата сега",
  plan: "Планиране на подмяната",
  assistant: "AI асистент"
};

export default function App() {
  const summary = usePolling(api.summary, LIVE_MS);
  const outages = usePolling(api.outages, LIVE_MS);
  const districts = usePolling(api.districts, SLOW_MS);
  const network = usePolling(api.network, STATIC_MS);
  // The models are retrained by a job, so the
  // risk layer changes rarely.
  const risk = usePolling(api.risk, SLOW_MS);
  const models = usePolling(api.models, SLOW_MS);
  const forecast = usePolling(api.forecast, SLOW_MS);
  const timeline = usePolling(api.timeline, SLOW_MS);
  const replay = useReplay(timeline.data);

  const [tab, setTab] = useState<Tab>("monitor");
  const [budgetKm, setBudgetKm] = useState(10);
  const recommendation = useQuery(() => api.recommendations(budgetKm), String(budgetKm));
  const plan = useMemo(() => planPieces(recommendation.data), [recommendation.data]);
  const districtNames = useMemo(
    () => (districts.data?.features?.map((feature) => feature.properties.name) ?? []).sort((a, b) => a.localeCompare(b, "bg")),
    [districts.data]
  );

  // Kept here, so the conversation survives a
  // switch to another tab and back.
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [selection, setSelection] = useState<Selection>(null);
  const [place, setPlace] = useState<Address | null>(null);
  const [visible, setVisible] = useState<Record<LayerGroup, boolean>>({
    outages: true,
    risk: false,
    districts: true,
    network: true,
    plan: false
  });

  // The plan is read against the risk, so both
  // layers come on with the planning tab; the
  // replay belongs to the monitoring one.
  const openTab = (next: Tab) => {
    setTab(next);
    setSelection(null);
    setPlace(null);
    if (next !== "monitor") {
      replay.live();
    }
    if (next === "plan") {
      setVisible((value) => ({ ...value, risk: true, plan: true }));
    }
  };

  // Escape leaves a detail view for the overview.
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setSelection(null);
        setPlace(null);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const outage =
    selection?.kind === "outage"
      ? outages.data?.features?.find((feature) => feature.properties.id === selection.id)
      : undefined;
  const cell =
    selection?.kind === "cell"
      ? risk.data?.features?.find((feature) => feature.properties.id === selection.id)
      : undefined;
  const selectOutage = (id: string) => setSelection({ kind: "outage", id });
  const frame = replay.index === null ? null : replay.frames[replay.index];
  const detail = Boolean(outage || cell || place);
  const monitor = tab === "monitor";
  // The chat gets a wider panel, for tables and
  // long answers.
  const wide = tab === "assistant" && !detail;
  const freshness = summary.data?.freshness_minutes;

  return (
    <>
      <div className="relative h-full overflow-hidden print:hidden">
        <TwinMap
          outages={replay.outages ?? outages.data}
          districts={districts.data}
          network={network.data}
          risk={risk.data}
          plan={plan}
          visible={visible}
          selection={selection}
          onSelect={(next) => {
            setSelection(next);
            setPlace(null);
          }}
          place={place}
          timeline={monitor}
          wide={wide}
        />
        {/* Shade behind the header and the timeline,
            so they read over any part of the city. */}
        <div className="pointer-events-none absolute inset-x-0 top-0 h-40 bg-linear-to-b from-night/90 via-night/40 to-transparent" />
        <div className="pointer-events-none absolute inset-x-0 bottom-0 h-44 bg-linear-to-t from-night/80 to-transparent" />

        <NavRail tab={tab} onTab={openTab} onPrint={() => window.print()} />

        <LiveHeader
          residents={frame ? frame.residents : (summary.data?.affected_heated_residents ?? null)}
          replayAt={frame ? frame.at : null}
          offline={Boolean(summary.error ?? outages.error)}
          wide={wide}
        >
          <AddressSearch
            onPick={(address) => {
              setSelection(null);
              setPlace(address);
            }}
          />
        </LiveHeader>

        <MapLayers visible={visible} onToggle={(group) => setVisible((value) => ({ ...value, [group]: !value[group] }))} />

        <aside
          className={`glass absolute top-5 right-5 z-10 flex flex-col overflow-hidden rounded-3xl transition-[bottom,width] duration-300 ${
            monitor ? "bottom-[132px]" : "bottom-5"
          } ${wide ? "w-[560px]" : "w-[400px]"}`}
        >
          {!detail && (
            <header className="flex items-center justify-between border-b border-white/5 px-5 py-3.5">
              <Eyebrow className="text-mist">{TITLES[tab]}</Eyebrow>
              {monitor && freshness !== null && freshness !== undefined && (
                <span className="font-mono text-[11px] text-faint">
                  данни отпреди {formatDuration(freshness * 60000)}
                </span>
              )}
            </header>
          )}

          {tab === "assistant" && !detail ? (
            <AssistantPanel turns={turns} onTurns={setTurns} />
          ) : (
            <div className="min-h-0 flex-1 overflow-y-auto">
              {place && !outage ? (
                <AddressDetails address={place} onOutage={selectOutage} onClose={() => setPlace(null)} />
              ) : outage ? (
                <OutageDetails key={outage.properties.id} outage={outage.properties} onClose={() => setSelection(null)} />
              ) : cell ? (
                <RiskDetails key={cell.properties.id} cell={cell.properties} onClose={() => setSelection(null)} />
              ) : tab === "plan" ? (
                <PlanPanel
                  budgetKm={budgetKm}
                  onBudget={setBudgetKm}
                  recommendation={recommendation.data}
                  loading={recommendation.loading}
                  models={models.data}
                  districts={districtNames}
                  selectedId={selection?.kind === "piece" ? selection.id : null}
                  onSelect={(id) => setSelection({ kind: "piece", id })}
                />
              ) : (
                <div className="animate-rise space-y-5 p-5">
                  {summary.data ? <SummaryCards summary={summary.data} models={models.data} /> : <Skeleton />}
                  {forecast.data && <ForecastCard forecast={forecast.data} models={models.data} />}
                  <section>
                    <div className="flex items-center justify-between pb-2">
                      <Eyebrow>Най-големите сега</Eyebrow>
                      <span className="flex items-center gap-2 text-[11px] text-faint">
                        души на ТЕЦ
                        <ExportLink href={exports.outages}>CSV</ExportLink>
                      </span>
                    </div>
                    {outages.data && (
                      <OutageList
                        outages={outages.data}
                        selectedId={selection?.kind === "outage" ? selection.id : null}
                        onSelect={selectOutage}
                      />
                    )}
                  </section>
                </div>
              )}
            </div>
          )}

          {tab !== "assistant" && (
            <footer className="border-t border-white/5 px-5 py-2.5 text-[10px] text-faint">
              Данни: toplo.bg (+ Wayback Machine) · Sofiaplan · Open-Meteo · НСИ 2011
            </footer>
          )}
        </aside>

        {monitor && <Timeline replay={replay} />}
      </div>
      <div className="hidden print:block">
        <Report
          summary={summary.data}
          outages={outages.data}
          forecast={forecast.data}
          recommendation={recommendation.data}
          models={models.data}
        />
      </div>
    </>
  );
}

// Both plans as one layer; the age plan is drawn
// under the recommendation where they overlap.
function planPieces(recommendation: PlanRecommendation | null): PlanPieces | null {
  if (!recommendation) {
    return null;
  }
  const feature = (plan: "recommended" | "age") => (piece: PlanRecommendation["age"][number]) => ({
    type: "Feature" as const,
    geometry: piece.geometry,
    properties: { id: piece.id, plan }
  });
  return {
    type: "FeatureCollection",
    features: [...recommendation.age.map(feature("age")), ...recommendation.recommended.map(feature("recommended"))]
  };
}

function Skeleton() {
  return (
    <div className="grid animate-pulse grid-cols-2 gap-2.5">
      <div className="tile h-24" />
      <div className="tile h-24" />
      <div className="tile col-span-2 h-16" />
    </div>
  );
}
