import { useCallback, useMemo, useState } from "react";
import { Search } from "lucide-react";

import IncidentTable from "../components/incidents/IncidentTable";
import LoadingSpinner from "../components/common/LoadingSpinner";
import StateMessage from "../components/common/StateMessage";
import { Badge } from "../components/common/StatusBadge";
import { useNetworkData } from "../hooks/useNetworkData";
import { fetchIncidents } from "../services/api";
import { deriveSeverity, SEVERITY_META } from "../utils/analytics";
import { formatDateTime, formatDuration, formatNumber } from "../utils/formatters";

const CLASSIFICATION_FILTERS = [
  { key: "all", label: "All" },
  { key: "unplanned", label: "Unplanned" },
  { key: "planned", label: "Planned" },
];

const SEVERITY_FILTERS = [
  { key: "all", label: "All severities" },
  { key: "critical", label: "Critical" },
  { key: "high", label: "High" },
  { key: "medium", label: "Medium" },
  { key: "low", label: "Low" },
];

const IncidentDetail = ({ incident }) => {
  if (!incident) {
    return (
      <StateMessage
        variant="info"
        title="No incident selected"
        description="Select a row to view the full incident record and detection timeline."
        compact
      />
    );
  }

  const severity = deriveSeverity(incident);
  const meta = SEVERITY_META[severity];

  const rows = [
    { label: "Cell ID", value: incident.cell_id },
    { label: "Site ID", value: incident.site_id || "—" },
    { label: "Classification", value: incident.classification },
    { label: "Derived severity", value: meta.label },
    { label: "Detection (start)", value: formatDateTime(incident.start_ts) },
    { label: "Cleared (end)", value: formatDateTime(incident.end_ts) },
    { label: "Duration", value: formatDuration(incident.duration_minutes) },
    { label: "Down intervals", value: formatNumber(incident.down_intervals) },
  ];

  return (
    <div className="detail-panel">
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
        <div>
          <div className="table__mono" style={{ fontSize: 16 }}>{incident.cell_id}</div>
          <div className="text-faint" style={{ fontSize: 11.5, marginTop: 2 }}>
            Site {incident.site_id || "—"}
          </div>
        </div>
        <Badge tone={meta.tone}>{meta.label}</Badge>
      </div>

      <div className="kv-grid">
        {rows.map(({ label, value }) => (
          <div className="kv" key={label}>
            <div className="kv__label">{label}</div>
            <div className="kv__value">{value}</div>
          </div>
        ))}
      </div>

      <div className="inline-note inline-note--info">
        Severity is derived from outage duration; the incident API exposes no
        severity or resolution-status field.
      </div>
    </div>
  );
};

const Incidents = () => {
  const fetchIncidentList = useCallback(() => fetchIncidents({ limit: 500 }), []);
  const { data, loading, error } = useNetworkData(fetchIncidentList, {
    pollMs: 60000,
  });

  const [search, setSearch] = useState("");
  const [classification, setClassification] = useState("all");
  const [severityFilter, setSeverityFilter] = useState("all");
  const [selected, setSelected] = useState(null);

  const incidents = useMemo(() => data?.incidents || [], [data]);

  const filtered = useMemo(() => {
    const term = search.trim().toLowerCase();
    return incidents.filter((row) => {
      if (classification !== "all" && row.classification !== classification) return false;
      if (severityFilter !== "all" && deriveSeverity(row) !== severityFilter) return false;
      if (term) {
        const haystack = `${row.cell_id} ${row.site_id || ""}`.toLowerCase();
        if (!haystack.includes(term)) return false;
      }
      return true;
    });
  }, [incidents, search, classification, severityFilter]);

  const classificationCounts = useMemo(() => {
    const counts = { all: incidents.length, planned: 0, unplanned: 0 };
    incidents.forEach((row) => {
      counts[row.classification] = (counts[row.classification] || 0) + 1;
    });
    return counts;
  }, [incidents]);

  return (
    <div>
      <div className="page-head">
        <div>
          <h1 className="page-head__title">Incidents</h1>
          <p className="page-head__desc">
            Outage incidents detected by the pipeline. Filter by classification
            and derived severity, or search by cell or site.
          </p>
        </div>
      </div>

      <div className="toolbar">
        <div className="field">
          <Search size={15} className="field__icon" />
          <input
            className="input"
            type="text"
            placeholder="Search cell or site ID…"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
          />
        </div>

        <div className="filter-group">
          {CLASSIFICATION_FILTERS.map((item) => (
            <button
              key={item.key}
              type="button"
              className={`filter-chip${classification === item.key ? " is-active" : ""}`}
              onClick={() => setClassification(item.key)}
            >
              {item.label}
              <span className="filter-chip__count">
                {classificationCounts[item.key] ?? 0}
              </span>
            </button>
          ))}
        </div>

        <select
          className="select"
          value={severityFilter}
          onChange={(event) => setSeverityFilter(event.target.value)}
        >
          {SEVERITY_FILTERS.map((item) => (
            <option key={item.key} value={item.key}>
              {item.label}
            </option>
          ))}
        </select>

        <div className="toolbar__spacer" />
        <span className="toolbar__meta">
          {formatNumber(filtered.length)} of {formatNumber(incidents.length)} incidents
        </span>
      </div>

      <div className="grid grid--2-1">
        <section className="card">
          <div className="card__header">
            <div>
              <div className="card__title">Incident Listing</div>
              <div className="card__subtitle">Sorted by detection time</div>
            </div>
          </div>
          {loading ? (
            <LoadingSpinner label="Loading incidents…" />
          ) : error ? (
            <StateMessage
              variant="error"
              title="Failed to load incidents"
              description={error.message}
              compact
            />
          ) : !filtered.length ? (
            <StateMessage
              variant="empty"
              title="No incidents match the filters"
              description="Adjust the classification, severity or search term."
              compact
            />
          ) : (
            <IncidentTable
              incidents={filtered}
              selectedId={selected ? `${selected.cell_id}-${selected.start_ts}` : undefined}
              onSelect={setSelected}
            />
          )}
        </section>

        <section className="card">
          <div className="card__header">
            <div>
              <div className="card__title">Incident Details</div>
              <div className="card__subtitle">Full detection record</div>
            </div>
          </div>
          <div className="card__body">
            <IncidentDetail incident={selected} />
          </div>
        </section>
      </div>
    </div>
  );
};

export default Incidents;
