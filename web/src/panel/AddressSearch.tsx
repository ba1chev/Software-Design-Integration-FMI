import { useState } from "react";

import { api } from "../api/client";
import type { Address } from "../api/types";
import { formatAddress as label } from "../format";
import { useQuery } from "../hooks/useQuery";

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
      <input
        type="search"
        value={query}
        onChange={(event) => {
          setQuery(event.target.value);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        placeholder="Справка по адрес: ул. Беласица 5, Младост 3 бл. 351"
        aria-label="Справка по адрес"
        className="w-full rounded-lg bg-slate-100 px-3 py-1.5 text-sm placeholder:text-slate-400 focus:bg-white focus:outline-none focus:ring-2 focus:ring-red-200"
      />
      {open && ready && (
        <ul className="absolute inset-x-0 top-full z-10 mt-1 max-h-64 overflow-y-auto rounded-lg bg-white py-1 text-sm shadow-lg ring-1 ring-slate-200">
          {results.length === 0 && (
            <li className="px-3 py-1.5 text-slate-400">{found.loading ? "Търсене…" : "Няма такъв адрес"}</li>
          )}
          {results.map((address) => (
            <li key={address.id}>
              <button
                type="button"
                onClick={() => pick(address)}
                className="flex w-full items-baseline justify-between gap-2 px-3 py-1.5 text-left hover:bg-slate-50"
              >
                <span className="truncate">{label(address)}</span>
                <span className="shrink-0 text-xs text-slate-400">
                  {address.outages.length > 0 ? (
                    <span className="font-medium text-red-700">прекъсване</span>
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
