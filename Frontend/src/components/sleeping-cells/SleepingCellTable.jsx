import { Badge } from "../common/StatusBadge";
import StateMessage from "../common/StateMessage";
import { SEVERITY_META } from "../../utils/analytics";
import {
  formatDateTime,
  formatGb,
  formatRelativeTime,
} from "../../utils/formatters";

/**
 * Sleeping-cell detection results table.
 *
 * The backend's sleeping-cell detector exists but is NOT exposed through an API
 * endpoint, so `rows` is expected to be empty in the current build and the
 * empty state explains the missing integration. When an endpoint is added,
 * pass its results straight into `rows`.
 *
 * Expected row shape:
 *   { cell_id, site_id, last_active, average_traffic_gb, status, severity }
 *
 * @param {{ rows?: Array<Record<string, any>> }} props
 */
const SleepingCellTable = ({ rows = [] }) => (
  <div className="table-wrap">
    <table className="table">
      <thead>
        <tr>
          <th>Cell ID</th>
          <th>Site ID</th>
          <th>Last active</th>
          <th>Avg traffic</th>
          <th>Detection status</th>
          <th>Severity</th>
        </tr>
      </thead>
      <tbody>
        {rows.length ? (
          rows.map((row) => {
            const meta = SEVERITY_META[row.severity] || SEVERITY_META.medium;
            return (
              <tr key={row.cell_id}>
                <td className="table__mono">{row.cell_id}</td>
                <td className="table__mono">{row.site_id || "—"}</td>
                <td className="table__num nowrap">
                  {row.last_active ? (
                    <>
                      {formatDateTime(row.last_active)}
                      <div className="text-faint" style={{ fontSize: 11.5 }}>
                        {formatRelativeTime(row.last_active)}
                      </div>
                    </>
                  ) : (
                    "—"
                  )}
                </td>
                <td className="table__num">
                  {row.average_traffic_gb === undefined
                    ? "—"
                    : formatGb(row.average_traffic_gb, 3)}
                </td>
                <td>
                  <Badge tone="warning">{row.status || "Suspected"}</Badge>
                </td>
                <td>
                  <Badge tone={meta.tone}>{meta.label}</Badge>
                </td>
              </tr>
            );
          })
        ) : (
          <tr>
            <td colSpan={6} className="table__empty-cell">
              <StateMessage
                variant="unavailable"
                title="Sleeping-cell detection endpoint not available"
                description="The backend detector (detect_sleeping_cells) exists but no REST endpoint exposes its results yet. This table is wired and ready — it will populate automatically once a GET /sleeping-cells endpoint is added."
                compact
              />
            </td>
          </tr>
        )}
      </tbody>
    </table>
  </div>
);

export default SleepingCellTable;
