import { useCallback, useMemo, useState } from "react";
import { Search } from "lucide-react";

import CellTable from "../components/cells/CellTable";
import CellTimeline from "../components/cells/CellTimeline";
import LoadingSpinner from "../components/common/LoadingSpinner";
import StateMessage from "../components/common/StateMessage";
import { useNetworkData } from "../hooks/useNetworkData";
import { fetchReadings } from "../services/api";
import { groupReadingsByCell } from "../utils/analytics";
import { formatNumber } from "../utils/formatters";

const READINGS_LIMIT = 1000;

const STATUS_FILTERS = [
  { key: "all", label: "All" },
  { key: "healthy", label: "Healthy" },
  { key: "warning", label: "Warning" },
  { key: "critical", label: "Critical" },
  { key: "offline", label: "Offline" },
];

const CellMonitoring = () => {
  const fetchReadingList = useCallback(
    () => fetchReadings({ limit: READINGS_LIMIT }),
    [],
  );
  const { data, loading, error } = useNetworkData(fetchReadingList, {
    pollMs: 60000,
  });

  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("all");
  const [selectedId, setSelectedId] = useState(null);

  const readings = useMemo(() => data?.readings || [], [data]);

  const cells = useMemo(() => groupReadingsByCell(readings), [readings]);

  const counts = useMemo(() => {
    const base = { all: cells.length, healthy: 0, warning: 0, critical: 0, offline: 0 };
    cells.forEach((cell) => {
      base[cell.status] = (base[cell.status] || 0) + 1;
    });
    return base;
  }, [cells]);

  const filtered = useMemo(() => {
    const term = search.trim().toLowerCase();
    return cells.filter((cell) => {
      if (status !== "all" && cell.status !== status) return false;
      if (term && !cell.cell_id.toLowerCase().includes(term)) return false;
      return true;
    });
  }, [cells, search, status]);

  const selectedCell = useMemo(
    () => cells.find((cell) => cell.cell_id === selectedId) || null,
    [cells, selectedId],
  );

  const selectedReadings = useMemo(
    () => (selectedId ? readings.filter((row) => row.cell_id === selectedId) : []),
    [readings, selectedId],
  );

  return (
    <div>
      <div className="page-head">
        <div>
          <h1 className="page-head__title">Cell Monitoring</h1>
          <p className="page-head__desc">
            Cell inventory aggregated from the latest KPI readings, with
            availability, PRB utilisation and traffic trends per cell.
          </p>
        </div>
      </div>

      <div className="toolbar">
        <div className="field">
          <Search size={15} className="field__icon" />
          <input
            className="input"
            type="text"
            placeholder="Search cell ID…"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>

        <div className="filter-group">
          {STATUS_FILTERS.map((item) => (
            <button
              key={item.key}
              type="button"
              className={`filter-chip${status === item.key ? " is-active" : ""}`}
              onClick={() => setStatus(item.key)}
            >
              {item.label}
              <span className="filter-chip__count">{counts[item.key] ?? 0}</span>
            </button>
          ))}
        </div>

        <div className="toolbar__spacer" />
        <span className="toolbar__meta">
          {formatNumber(filtered.length)} of {formatNumber(cells.length)} cells
        </span>
      </div>

      <div className="grid grid--2-1">
        <section className="card">
          <div className="card__header">
            <div>
              <div className="card__title">Cell Inventory</div>
              <div className="card__subtitle">
                Aggregated from the latest {formatNumber(readings.length)} readings
              </div>
            </div>
          </div>
          {loading ? (
            <LoadingSpinner label="Loading cells…" />
          ) : error ? (
            <StateMessage
              variant="error"
              title="Failed to load cells"
              description={error.message}
              compact
            />
          ) : !filtered.length ? (
            <StateMessage
              variant="empty"
              title="No cells match the filters"
              description="Adjust the status filter or search term."
              compact
            />
          ) : (
            <CellTable
              cells={filtered}
              selectedId={selectedId}
              onSelect={(cell) => setSelectedId(cell.cell_id)}
            />
          )}
        </section>

        <section className="card">
          <div className="card__header">
            <div>
              <div className="card__title">Cell KPIs</div>
              <div className="card__subtitle">Selected cell detail &amp; traffic trend</div>
            </div>
          </div>
          <div className="card__body">
            <CellTimeline cell={selectedCell} readings={selectedReadings} />
          </div>
        </section>
      </div>

      <div className="section" style={{ marginTop: 16 }}>
        <div className="inline-note">
          Site IDs, vendor, band and per-cell latency are not exposed by the
          current API — the readings endpoint returns KPI samples keyed by
          cell_id only. Those columns are therefore omitted rather than faked.
        </div>
      </div>
    </div>
  );
};

export default CellMonitoring;
