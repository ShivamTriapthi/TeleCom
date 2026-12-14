import { Badge } from "../common/StatusBadge";
import {
  deriveSeverity,
  SEVERITY_META,
} from "../../utils/analytics";
import { formatDateTime, formatDuration, formatNumber } from "../../utils/formatters";

const classificationTone = (classification) =>
  classification === "unplanned" ? "critical" : "info";

/**
 * Incident listing table. Severity is derived from outage duration because the
 * API exposes no explicit severity field.
 *
 * @param {{
 *   incidents: Array<Record<string, any>>,
 *   selectedId?: string,
 *   onSelect?: (incident: object) => void,
 * }} props
 */
const IncidentTable = ({ incidents = [], selectedId, onSelect }) => (
  <div className="table-wrap">
    <table className="table">
      <thead>
        <tr>
          <th>Severity</th>
          <th>Cell / Site</th>
          <th>Classification</th>
          <th>Detected</th>
          <th>Duration</th>
          <th>Down intervals</th>
        </tr>
      </thead>
      <tbody>
        {incidents.map((incident) => {
          const severity = deriveSeverity(incident);
          const meta = SEVERITY_META[severity];
          const rowId = `${incident.cell_id}-${incident.start_ts}`;
          return (
            <tr
              key={rowId}
              className={`is-clickable${selectedId === rowId ? " is-selected" : ""}`}
              onClick={() => onSelect?.(incident)}
            >
              <td>
                <Badge tone={meta.tone}>{meta.label}</Badge>
              </td>
              <td>
                <div className="table__mono">{incident.cell_id}</div>
                <div className="text-faint" style={{ fontSize: 11.5 }}>
                  Site {incident.site_id || "—"}
                </div>
              </td>
              <td>
                <Badge tone={classificationTone(incident.classification)}>
                  {incident.classification}
                </Badge>
              </td>
              <td className="table__num nowrap">
                {formatDateTime(incident.start_ts)}
              </td>
              <td className="table__num">
                {formatDuration(incident.duration_minutes)}
              </td>
              <td className="table__num">{formatNumber(incident.down_intervals)}</td>
            </tr>
          );
        })}
      </tbody>
    </table>
  </div>
);

export default IncidentTable;
