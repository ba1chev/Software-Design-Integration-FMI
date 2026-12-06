import type { OutageKind, OutageState } from "./api/types";

export const KIND_LABELS: Record<OutageKind, string> = {
  accident: "Авария",
  repairs: "Ремонт",
  disrupted_heat_supply_zone: "Нарушено топлоподаване",
  no_heat_supply_zone: "Без топлоподаване"
};

export const STATE_LABELS: Record<OutageState, string> = {
  published: "Предстоящо",
  active: "Активно",
  overdue: "Просрочено",
  restored: "Възстановено"
};

// One colour per kind, shared by the map and the panel.
// Neon on the dark map: the breakdowns burn pink
// and orange, the planned repairs stay cool.
export const KIND_COLORS: Record<OutageKind, string> = {
  accident: "#ff4d8d",
  no_heat_supply_zone: "#ff7a45",
  disrupted_heat_supply_zone: "#ffc94d",
  repairs: "#6e8bff"
};

export const OVERDUE_COLOR = "#c77dff";
export const NETWORK_COLOR = "#3be3ff";

export const STATE_STYLES: Record<OutageState, string> = {
  published: "bg-cyan-400/10 text-cyan-200 ring-cyan-300/20",
  active: "bg-pink-500/15 text-pink-200 ring-pink-400/25",
  overdue: "bg-violet-500/20 text-violet-200 ring-violet-400/30",
  restored: "bg-emerald-400/10 text-emerald-200 ring-emerald-300/20"
};

// Features of a risk cell in plain language,
// with the unit shown after the value.
export const FEATURE_LABELS: Record<string, { label: string; unit?: string }> = {
  accidents_decayed: { label: "Скорошни аварии в клетката" },
  neighbour_accidents_decayed: { label: "Скорошни аварии в съседните клетки" },
  repairs_decayed: { label: "Скорошни ремонти" },
  days_since_accident: { label: "Дни от последната авария", unit: "дни" },
  heated_dwellings: { label: "Жилища на ТЕЦ" },
  residents: { label: "Жители" },
  buildings: { label: "Сгради" },
  built_year: { label: "Средна година на строеж" },
  heated_before_1970: { label: "Дял жилища отпреди 1970" },
  hot_water_m: { label: "Топлопроводи в клетката", unit: "м" },
  steam_m: { label: "Паропроводи в клетката", unit: "м" },
  trunk_distance_m: { label: "До най-близкия топлопровод", unit: "м" }
};

export const PIPE_LABELS: Record<string, string> = {
  hot_water: "топлопровод",
  steam: "паропровод"
};

// Colours of the two plans on the map and in the
// panel: the model's choice and the age rule.
export const PLAN_COLORS = {
  recommended: "#7cf0b0",
  age: "#8b9bc7"
};
