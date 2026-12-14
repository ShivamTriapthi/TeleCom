import { useCallback, useEffect, useRef, useState } from "react";

/**
 * Generic data hook for API-backed screens.
 *
 * Handles loading, error and empty states once, so pages/feature components
 * stay declarative. Supports optional polling for near-real-time dashboards.
 *
 * @param {() => Promise<any>} fetcher  Stable fetch function (e.g. from api.js).
 * @param {{ enabled?: boolean, pollMs?: number }} [options]
 */
export const useNetworkData = (fetcher, options = {}) => {
  const { enabled = true, pollMs = 0 } = options;

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(enabled);
  const [error, setError] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);

  // Keep the latest fetcher without re-triggering effects when it is inline.
  const fetcherRef = useRef(fetcher);
  fetcherRef.current = fetcher;

  const load = useCallback(async (opts = {}) => {
    const { silent = false } = opts;
    if (!silent) setLoading(true);
    setError(null);
    try {
      const result = await fetcherRef.current();
      setData(result);
      setLastUpdated(new Date());
      return result;
    } catch (err) {
      setError(err);
      return null;
    } finally {
      if (!silent) setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (!enabled) {
      setLoading(false);
      return undefined;
    }

    let cancelled = false;
    let timer;

    const run = async () => {
      await load();
      if (!cancelled && pollMs > 0) {
        timer = setInterval(() => {
          load({ silent: true });
        }, pollMs);
      }
    };

    run();

    return () => {
      cancelled = true;
      if (timer) clearInterval(timer);
    };
  }, [enabled, pollMs, load]);

  return {
    data,
    loading,
    error,
    lastUpdated,
    reload: () => load(),
    refresh: () => load({ silent: true }),
  };
};

export default useNetworkData;
