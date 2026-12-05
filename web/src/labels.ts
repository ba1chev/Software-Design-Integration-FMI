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
