import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";

import { api } from "../api/client";
import type { AssistantCall, AssistantInfo, ChatTurn } from "../api/types";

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
  get_model_quality: "качество на моделите"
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
      <div className="min-h-0 flex-1 space-y-3 overflow-y-auto px-4 py-3">
        {turns.length === 0 && (
          <div className="space-y-3">
            <p className="text-sm text-slate-600">
              Питайте за състоянието на мрежата, риска, сценарии и препоръки. Асистентът отговаря само с данни от
              двойника и показва кои справки е направил.
            </p>
            <div className="flex flex-col gap-1.5">
              {SUGGESTIONS.map((suggestion) => (
                <button
                  key={suggestion}
                  type="button"
                  onClick={() => ask(suggestion)}
                  className="rounded-lg px-3 py-2 text-left text-sm text-slate-700 ring-1 ring-slate-200 transition hover:bg-violet-50 hover:ring-violet-200"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}

        {turns.map((turn, index) =>
          turn.role === "user" ? (
            <div key={index} className="flex justify-end">
              <div className="max-w-[85%] rounded-2xl rounded-br-md bg-slate-900 px-3 py-2 text-sm text-white">
                {turn.content}
              </div>
            </div>
          ) : (
            <div key={index} className="max-w-[95%]">
              <div
                className={`space-y-1.5 rounded-2xl rounded-bl-md px-3 py-2 text-sm ${
                  turn.error ? "bg-red-50 text-red-800" : "bg-slate-50 text-slate-800 ring-1 ring-slate-200/70"
                }`}
              >
                <Rich text={turn.content} />
              </div>
              {turn.calls && <Calls calls={turn.calls} seconds={turn.seconds} />}
            </div>
          )
        )}

        {pending && (
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <span className="flex gap-1">
              <span className="size-1.5 animate-bounce rounded-full bg-violet-500" />
              <span className="size-1.5 animate-bounce rounded-full bg-violet-500 [animation-delay:150ms]" />
              <span className="size-1.5 animate-bounce rounded-full bg-violet-500 [animation-delay:300ms]" />
            </span>
            Проверява данните на двойника… (локален модел, до половин минута)
          </div>
        )}
        <div ref={end} />
      </div>

      <form onSubmit={submit} className="border-t border-slate-100 p-3">
        <div className="flex items-end gap-2 rounded-xl bg-white px-3 py-2 ring-1 ring-slate-300 focus-within:ring-2 focus-within:ring-violet-500">
          <textarea
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={onKey}
            rows={1}
            placeholder="Въпрос към двойника…"
            aria-label="Въпрос към асистента"
            className="max-h-28 min-h-6 flex-1 resize-none bg-transparent text-sm outline-none placeholder:text-slate-400"
          />
          <button
            type="submit"
            disabled={pending || !draft.trim()}
            className="rounded-lg bg-violet-600 px-3 py-1 text-xs font-medium text-white transition hover:bg-violet-700 disabled:bg-slate-300"
          >
            Питай
          </button>
        </div>
        {info?.problem && <p className="mt-1.5 text-xs text-amber-700">{info.problem}</p>}
        <p className="mt-1.5 text-[10px] text-slate-400">
          {modelLabel(info)} · данните идват от Twin API · решенията остават у вас
        </p>
      </form>
    </div>
  );
}

function Calls({ calls, seconds }: { calls: AssistantCall[]; seconds?: number }) {
  return (
    <div className="mt-1 flex flex-wrap items-center gap-1 px-1 text-[11px] text-slate-500">
      <span>{calls.length ? "Справки:" : "Без справки"}</span>
      {calls.map((call, index) => (
        <span
          key={index}
          title={`${call.tool}(${JSON.stringify(call.arguments)})${call.error ? ` · ${call.error}` : ""}`}
          className={`rounded-full px-2 py-0.5 ring-1 ${
            call.error ? "bg-red-50 text-red-700 ring-red-200" : "bg-white ring-slate-200"
          }`}
        >
          {TOOL_LABELS[call.tool] ?? call.tool}
          {describe(call.arguments)}
        </span>
      ))}
      {seconds !== undefined && <span className="text-slate-400">· {seconds.toFixed(0)} с</span>}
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
// "- " lists and **bold**. It is turned into
// elements, never into raw HTML.
function Rich({ text }: { text: string }) {
  const blocks = text.split(/\n{2,}/);
  return (
    <>
      {blocks.map((block, index) => {
        const lines = block.split("\n").filter((line) => line.trim());
        const items = lines.filter((line) => /^\s*([-*•]|\d+\.)\s+/.test(line));
        if (items.length === lines.length && items.length > 0) {
          return (
            <ul key={index} className="list-disc space-y-1 pl-4">
              {items.map((line, item) => (
                <li key={item}>{inline(line.replace(/^\s*([-*•]|\d+\.)\s+/, ""))}</li>
              ))}
            </ul>
          );
        }
        return (
          <p key={index} className="whitespace-pre-line">
            {inline(block)}
          </p>
        );
      })}
    </>
  );
}

function inline(text: string) {
  return text.split(/(\*\*[^*]+\*\*)/).map((part, index) =>
    part.startsWith("**") && part.endsWith("**") ? (
      <strong key={index} className="font-semibold">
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
