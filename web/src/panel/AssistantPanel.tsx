import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";

import { api } from "../api/client";
import type { AssistantCall, AssistantInfo, ChatTurn } from "../api/types";
import Icon from "../ui/Icon";

interface AssistantPanelProps {
  turns: ChatTurn[];
  onTurns: (update: (turns: ChatTurn[]) => ChatTurn[]) => void;
}

const SUGGESTIONS = [
  "Колко души са без отопление сега?",
  "Кои квартали са най-застрашени от аварии и защо?",
  "Какво ще стане при застудяване до −12 °C през седмицата?",
  "Кои участъци да подменим с 10 км бюджет?"
];

// Tools in plain words, shown under every answer.
const TOOL_LABELS: Record<string, string> = {
  get_summary: "текущо състояние",
  list_outages: "прекъсвания",
  get_districts: "райони",
  get_risk: "риск по клетки",
  recommend_replacements: "препоръки",
  simulate_scenario: "симулация",
  get_model_quality: "качество на моделите",
  find_address: "адрес",
  get_forecast: "прогноза за аварии",
  get_repair_windows: "прозорци за ремонт"
};

// Only the visible text goes back to the server,
// and only the latest turns, as the API caps it.
const HISTORY = 12;

export default function AssistantPanel({ turns, onTurns }: AssistantPanelProps) {
  const [draft, setDraft] = useState("");
  const [pending, setPending] = useState(false);
  const [info, setInfo] = useState<AssistantInfo | null>(null);
  const end = useRef<HTMLDivElement>(null);

  // The provider is chosen when the API starts, so
  // it is read once for the footer.
  useEffect(() => {
    api.assistant().then(setInfo).catch(() => setInfo(null));
  }, []);

  // Braces matter: newer browsers return a promise
  // from scrollIntoView, which is not a clean-up.
  useEffect(() => {
    end.current?.scrollIntoView({ behavior: "smooth" });
  }, [turns, pending]);

  const ask = (question: string) => {
    const text = question.trim();
    if (!text || pending) {
      return;
    }
    const history = [...turns.filter((turn) => !turn.error), { role: "user" as const, content: text }];
    onTurns((current) => [...current, { role: "user", content: text }]);
    setDraft("");
    setPending(true);
    api
      .ask(history.slice(-HISTORY).map(({ role, content }) => ({ role, content })))
      .then((answer) =>
        onTurns((current) => [
          ...current,
          { role: "assistant", content: answer.answer, calls: answer.calls, seconds: answer.seconds }
        ])
      )
      .catch(() =>
        onTurns((current) => [
          ...current,
          {
            role: "assistant",
            content:
              info?.provider === "bedrock"
                ? "Асистентът не е достъпен. Проверете достъпа до Amazon Bedrock (aws configure, регион, достъп до модела)."
                : "Асистентът не е достъпен. Проверете дали Ollama работи локално.",
            error: true
          }
        ])
      )
      .finally(() => setPending(false));
  };

  const submit = (event: FormEvent) => {
    event.preventDefault();
    ask(draft);
  };
  const onKey = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      ask(draft);
    }
  };

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="min-h-0 flex-1 space-y-4 overflow-y-auto p-5">
        {turns.length === 0 && (
          <div className="animate-rise space-y-4">
            <div className="flex items-center gap-3">
              <span className="grid size-10 place-items-center rounded-2xl bg-linear-to-br from-cyan to-violet text-night shadow-[0_0_24px_rgb(59_227_255/0.35)]">
                <Icon name="spark" size={20} />
              </span>
              <div>
                <div className="font-display text-base font-semibold">Питай двойника</div>
                <div className="text-xs text-dim">{modelLabel(info)}</div>
              </div>
            </div>
            <p className="text-sm leading-relaxed text-mist">
              Питайте за състоянието на мрежата, риска, сценарии и препоръки. Асистентът отговаря само с данни от
              двойника и показва кои справки е направил.
            </p>
            <div className="flex flex-col gap-2">
              {SUGGESTIONS.map((suggestion) => (
                <button
                  key={suggestion}
                  type="button"
                  onClick={() => ask(suggestion)}
                  className="tile px-3.5 py-2.5 text-left text-sm transition hover:bg-cyan/10 hover:shadow-[inset_0_0_0_1px_rgb(59_227_255/0.3)]"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}

        {turns.map((turn, index) =>
          turn.role === "user" ? (
            <div key={index} className="animate-rise flex justify-end">
              <div className="max-w-[85%] rounded-2xl rounded-br-md bg-linear-to-br from-amber to-[#ff8a5c] px-3.5 py-2 text-sm font-medium text-night">
                {turn.content}
              </div>
            </div>
          ) : (
            <div key={index} className="animate-rise max-w-[95%]">
              <div
                className={`space-y-2 rounded-2xl rounded-bl-md px-3.5 py-2.5 text-sm leading-relaxed ${
                  turn.error ? "bg-neon/15 text-pink-100 ring-1 ring-neon/30" : "tile text-ink"
                }`}
              >
                <Rich text={turn.content} />
              </div>
              {turn.calls && <Calls calls={turn.calls} seconds={turn.seconds} />}
            </div>
          )
        )}

        {pending && (
          <div className="flex items-center gap-2 text-xs text-dim">
            <span className="flex gap-1">
              <span className="size-1.5 animate-bounce rounded-full bg-cyan" />
              <span className="size-1.5 animate-bounce rounded-full bg-violet [animation-delay:150ms]" />
              <span className="size-1.5 animate-bounce rounded-full bg-neon [animation-delay:300ms]" />
            </span>
            Проверява данните на двойника…
            {info?.provider === "ollama" ? " (локален модел, до половин минута)" : ""}
          </div>
        )}
        <div ref={end} />
      </div>

      <form onSubmit={submit} className="border-t border-white/5 p-4">
        <div className="flex items-end gap-2 rounded-2xl bg-white/5 px-3.5 py-2.5 ring-1 ring-white/10 transition focus-within:ring-cyan/50 focus-within:shadow-[0_0_24px_rgb(59_227_255/0.12)]">
          <textarea
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={onKey}
            rows={1}
            placeholder="Въпрос към двойника…"
            aria-label="Въпрос към асистента"
            className="max-h-28 min-h-6 flex-1 resize-none bg-transparent text-sm outline-none placeholder:text-dim"
          />
          <button
            type="submit"
            disabled={pending || !draft.trim()}
            className="rounded-xl bg-cyan px-3 py-1 text-xs font-semibold text-night transition hover:shadow-[0_0_16px_rgb(59_227_255/0.5)] disabled:bg-white/10 disabled:text-dim"
          >
            Питай
          </button>
        </div>
        {info?.problem && <p className="mt-2 text-xs text-amber">{info.problem}</p>}
        <p className="mt-2 text-[10px] text-faint">
          {modelLabel(info)} · данните идват от Twin API · решенията остават у вас
        </p>
      </form>
    </div>
  );
}

function Calls({ calls, seconds }: { calls: AssistantCall[]; seconds?: number }) {
  return (
    <div className="mt-1.5 flex flex-wrap items-center gap-1 px-1 text-[11px] text-dim">
      <span>{calls.length ? "Справки:" : "Без справки"}</span>
      {calls.map((call, index) => (
        <span
          key={index}
          title={`${call.tool}(${JSON.stringify(call.arguments)})${call.error ? ` · ${call.error}` : ""}`}
          className={`rounded-full px-2 py-0.5 ring-1 ${
            call.error ? "bg-neon/10 text-pink-200 ring-neon/30" : "bg-cyan/5 text-cyan-100 ring-cyan/20"
          }`}
        >
          {TOOL_LABELS[call.tool] ?? call.tool}
          {describe(call.arguments)}
        </span>
      ))}
      {seconds !== undefined && <span className="text-faint">· {seconds.toFixed(0)} с</span>}
    </div>
  );
}

// Short form of the arguments, e.g. " · −12 °C, 7 дни".
function describe(args: Record<string, unknown>): string {
  const parts: string[] = [];
  if (typeof args.temperature === "number") parts.push(`${args.temperature} °C`);
  if (typeof args.horizon_days === "number") parts.push(`${args.horizon_days} дни`);
  if (typeof args.budget_km === "number") parts.push(`${args.budget_km} км`);
  if (typeof args.replacement_km === "number") parts.push(`подмяна ${args.replacement_km} км`);
  if (typeof args.district === "string") parts.push(args.district);
  if (typeof args.area === "string") parts.push(args.area);
  return parts.length ? ` · ${parts.join(", ")}` : "";
}

// The model writes light Markdown: paragraphs,
// lists (nested by indent), **bold** and tables.
// Runs of lines of one kind become one element,
// never raw HTML.
const ITEM = /^(\s*)([-*•]|\d+\.)\s+/;
const ROW = /^\s*\|.*\|\s*$/;

type Run = { kind: "list" | "table" | "text"; lines: string[] };

function Rich({ text }: { text: string }) {
  const runs: Run[] = [];
  for (const line of text.split("\n")) {
    if (!line.trim()) {
      runs.push({ kind: "text", lines: [] });
      continue;
    }
    const kind = ROW.test(line) ? "table" : ITEM.test(line) ? "list" : "text";
    const last = runs[runs.length - 1];
    if (last && last.kind === kind && (kind !== "text" || last.lines.length > 0)) {
      last.lines.push(line);
    } else {
      runs.push({ kind, lines: [line] });
    }
  }
  return (
    <>
      {runs
        .filter((run) => run.lines.length > 0)
        .map((run, index) =>
          run.kind === "list" ? (
            <List key={index} lines={run.lines} />
          ) : run.kind === "table" ? (
            <Table key={index} lines={run.lines} />
          ) : (
            <p key={index} className="whitespace-pre-line">
              {inline(run.lines.join("\n"))}
            </p>
          )
        )}
    </>
  );
}

function List({ lines }: { lines: string[] }) {
  return (
    <ul className="space-y-1">
      {lines.map((line, index) => {
        const [, indent, marker] = ITEM.exec(line)!;
        const numbered = /\d/.test(marker);
        return (
          <li key={index} className="flex gap-2" style={{ paddingLeft: indent.length ? "1rem" : 0 }}>
            <span className={`shrink-0 ${numbered ? "font-mono text-xs leading-5 text-cyan" : "text-amber"}`}>
              {numbered ? marker : "•"}
            </span>
            <span>{inline(line.replace(ITEM, ""))}</span>
          </li>
        );
      })}
    </ul>
  );
}

function Table({ lines }: { lines: string[] }) {
  const cells = (line: string) => line.trim().replace(/^\||\|$/g, "").split("|").map((cell) => cell.trim());
  // The second row of a Markdown table only marks
  // the columns, e.g. |---|---:|.
  const rows = lines.filter((line) => !/^\s*\|[\s:|-]+\|\s*$/.test(line)).map(cells);
  const [head, ...body] = rows;
  return (
    <div className="overflow-x-auto rounded-xl ring-1 ring-white/10">
      <table className="w-full text-xs">
        <thead className="bg-white/5 text-dim">
          <tr>
            {head.map((cell, index) => (
              <th key={index} className={`px-2.5 py-1.5 font-medium ${index ? "text-right" : "text-left"}`}>
                {inline(cell)}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-white/5">
          {body.map((row, index) => (
            <tr key={index}>
              {row.map((cell, column) => (
                <td key={column} className={`px-2.5 py-1.5 ${column ? "whitespace-nowrap text-right font-mono" : ""}`}>
                  <Cell text={cell} number={column > 0} />
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// A value with its band, e.g. "73,0 (62–84)", puts
// the band on a small second line, so the numbers
// keep to one line and the table to the panel.
function Cell({ text, number }: { text: string; number: boolean }) {
  const band = number ? /^(.*\S)\s+(\([^)]*\))$/.exec(text) : null;
  if (!band) {
    return <>{inline(text)}</>;
  }
  return (
    <>
      {inline(band[1])}
      <span className="block text-[10px] text-faint">{band[2]}</span>
    </>
  );
}

function inline(text: string) {
  return text.split(/(\*\*[^*]+\*\*)/).map((part, index) =>
    part.startsWith("**") && part.endsWith("**") ? (
      <strong key={index} className="font-semibold text-amber">
        {part.slice(2, -2)}
      </strong>
    ) : (
      part
    )
  );
}

function modelLabel(info: AssistantInfo | null): string {
  if (!info) {
    return "AI асистент";
  }
  return info.provider === "bedrock"
    ? `Claude (${info.model.replace(/^(\w+\.)?anthropic\./, "")}) в Amazon Bedrock`
    : `Локален модел ${info.model} (Ollama)`;
}
