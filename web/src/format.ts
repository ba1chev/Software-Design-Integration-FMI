const numberFormat = new Intl.NumberFormat("bg-BG");
const compactFormat = new Intl.NumberFormat("bg-BG", { notation: "compact", maximumFractionDigits: 1 });

const dateFormat = new Intl.DateTimeFormat("bg-BG", {
  day: "2-digit",
  month: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "Europe/Sofia"
});

// Bulgarian appends " ч." to a time without a date;
// on the screen the hour reads better bare.
const clockFormat = new Intl.DateTimeFormat("bg-BG", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Sofia" });
const momentFormat = new Intl.DateTimeFormat("bg-BG", {
  weekday: "short",
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "Europe/Sofia"
});

export function formatClock(value: string | number | Date): string {
  return clockFormat.format(new Date(value)).replace(/\s?ч\.$/, "");
}

// Weekday and hour, e.g. "вт, 11:22".
export function formatMoment(value: string | number | Date): string {
  return momentFormat.format(new Date(value)).replace(/\s?ч\.$/, "");
}

export function formatNumber(value: number): string {
  return numberFormat.format(value);
}

// Large counts such as resident-hours, e.g. "5,9 млн.".
export function formatCompact(value: number): string {
  return compactFormat.format(value);
}

export function formatPercent(value: number, digits = 0): string {
  return `${(value * 100).toFixed(digits).replace(".", ",")} %`;
}

export function formatDate(value: string | null): string {
  return value ? dateFormat.format(new Date(value)) : "—";
}

// With a real minus sign, which lines up with the
// digits in the display font.
export function formatTemperature(value: number | null, unit = " °C"): string {
  return value === null ? "—" : `${value.toFixed(1).replace(".", ",").replace("-", "−")}${unit}`;
}

// Short human duration, e.g. "3 д 4 ч" or "45 мин".
export function formatDuration(milliseconds: number): string {
  const minutes = Math.round(Math.abs(milliseconds) / 60000);
  if (minutes < 60) {
    return `${minutes} мин`;
  }
  const hours = Math.floor(minutes / 60);
  if (hours < 24) {
    return `${hours} ч ${minutes % 60} мин`;
  }
  return `${Math.floor(hours / 24)} д ${hours % 24} ч`;
}

// Census streets are upper case with their kind as
// a prefix ("УЛ.БЕЛАСИЦА", "Ж.К.МЛАДОСТ 3"), and the
// number of an estate address is a block.
const STREET_PREFIXES: [string, string][] = [
  ["УЛ.", "ул. "],
  ["БУЛ.", "бул. "],
  ["Ж.К.", "ж.к. "],
  ["КВ.", "кв. "],
  ["ПЛ.", "пл. "]
];

export function formatAddress(address: { street: string | null; number: string | null }): string {
  const raw = address.street ?? "";
  const [code, prefix] = STREET_PREFIXES.find(([code]) => raw.startsWith(code)) ?? ["", ""];
  const name = raw
    .slice(code.length)
    .split(" ")
    .map((word) => (/^[IVX]+$/.test(word) ? word : word.charAt(0) + word.slice(1).toLowerCase()))
    .join(" ");
  const number = address.number ? (prefix === "ж.к. " ? `, бл. ${address.number}` : ` ${address.number}`) : "";
  return `${prefix}${name}${number}`.trim();
}
