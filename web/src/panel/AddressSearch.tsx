import { useState } from "react";

import { api } from "../api/client";
import type { Address } from "../api/types";
import { formatAddress as label } from "../format";
import { useQuery } from "../hooks/useQuery";
import Icon from "../ui/Icon";

// Searches start from three characters, so a first
// letter does not list half of the city.
const MIN_QUERY = 3;

export default function AddressSearch({ onPick }: { onPick: (address: Address) => void }) {
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const term = query.trim();
  const ready = term.length >= MIN_QUERY;
  const found = useQuery(() => (ready ? api.addresses(term) : Promise.resolve([])), term, 300);
  const results = ready ? found.data ?? [] : [];

  const pick = (address: Address) => {
    setOpen(false);
    setQuery(label(address));
    onPick(address);
  };

  return (
    <div className="relative">
      <label className="glass flex items-center gap-2.5 rounded-2xl px-4 py-3 text-dim transition focus-within:shadow-[0_0_0_1px_rgb(59_227_255/0.5),0_0_24px_rgb(59_227_255/0.15)]">
        <Icon name="search" size={16} />
        <input
          type="search"
          value={query}
          onChange={(event) => {
            setQuery(event.target.value);
            setOpen(true);
          }}
          onFocus={() => setOpen(true)}
          onBlur={() => window.setTimeout(() => setOpen(false), 150)}
          placeholder="Моят адрес има ли парно?"
          aria-label="Справка по адрес, напр. ул. Беласица 5 или Младост 3 бл. 351"
          className="min-w-0 flex-1 bg-transparent text-sm text-ink outline-none placeholder:text-dim"
        />
      </label>
      {open && ready && (
        <ul className="glass animate-rise absolute inset-x-0 top-full z-30 mt-2 max-h-72 overflow-y-auto rounded-2xl p-1.5 text-sm">
          {results.length === 0 && (
            <li className="px-3 py-2 text-dim">{found.loading ? "Търсене…" : "Няма такъв адрес"}</li>
          )}
          {results.map((address) => (
            <li key={address.id}>
              <button
                type="button"
                onMouseDown={(event) => event.preventDefault()}
                onClick={() => pick(address)}
                className="flex w-full items-center justify-between gap-2 rounded-xl px-3 py-2 text-left transition hover:bg-white/5"
              >
                <span className="truncate">{label(address)}</span>
                <span className="shrink-0 text-xs text-dim">
                  {address.outages.length > 0 ? (
                    <span className="inline-flex items-center gap-1.5 font-medium text-pink-300">
                      <span className="glow-dot size-1.5 rounded-full bg-neon text-neon" />
                      прекъсване
                    </span>
                  ) : (
                    address.district
                  )}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
