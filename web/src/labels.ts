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
export const KIND_COLORS: Record<OutageKind, string> = {
  accident: "#dc2626",
  no_heat_supply_zone: "#9f1239",
  disrupted_heat_supply_zone: "#f97316",
  repairs: "#2563eb"
};

export const STATE_STYLES: Record<OutageState, string> = {
  published: "bg-sky-100 text-sky-800",
  active: "bg-red-100 text-red-800",
  overdue: "bg-violet-100 text-violet-800",
  restored: "bg-emerald-100 text-emerald-800"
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
  recommended: "#7c3aed",
  age: "#1e293b"
};
