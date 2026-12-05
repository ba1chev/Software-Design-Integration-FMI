import { useEffect, useRef, useState } from "react";

export interface Query<T> {
  data: T | null;
  error: string | null;
  loading: boolean;
}

// Loads data whenever the key changes, after a
// short pause, so a slider does not send one
// request per step. Late answers are dropped.
export function useQuery<T>(load: () => Promise<T>, key: string, delayMs = 250): Query<T> {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const loadRef = useRef(load);
  loadRef.current = load;

  useEffect(() => {
    let current = true;
    setLoading(true);
    const timer = window.setTimeout(() => {
      loadRef
        .current()
        .then((value) => {
          if (current) {
            setData(value);
            setError(null);
          }
        })
        .catch((reason: unknown) => current && setError(String(reason)))
        .finally(() => current && setLoading(false));
    }, delayMs);
    return () => {
      current = false;
      window.clearTimeout(timer);
    };
  }, [key, delayMs]);

  return { data, error, loading };
}
