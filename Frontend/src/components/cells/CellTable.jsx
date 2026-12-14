import { StatusBadge } from "../common/StatusBadge";
import { formatNumber, formatPercent } from "../../utils/formatters";

const STATUS_ORDER = { offline: 0, critical: 1, warning: 2, healthy: 3, unknown: 4 };

/**
 * Cell inventory table with derived operational status and KPIs.
 *
 * NOTE: The backend exposes no /cells endpoint. Rows are aggregated from the
 * latest GET /readings samples, so only KPI-derived fields are available
 * (site_id, vendor and band are not present on readings).
 *
 * @param {{
 *   cells: Array<Record<string, any>>,
 *   selectedId?: string,
 *   onSelect?: (cell: object) => void,
 * }} props
 */
const CellTable = ({ cells = [], selectedId, onSelect }) => {
  const ordered = [...cells].sort(
    (a, b) => (STATUS_ORDER[a.status] ?? 9) - (STATUS_ORDER[b.status] ?? 9),
  );

  return (
    <div className="table-wrap">
      <table className="table">
        <thead>
          <tr>
            <th>Cell ID</th>
            <th>Status</th>
            <th>Availability</th>
            <th>Avg PRB</th>
            <th>Traffic</th>
            <th>Drop calls</th>
          </tr>
        </thead>
        <tbody>
          {ordered.map((cell) => (
            <tr
              key={cell.cell_id}
              className={`is-clickable${selectedId === cell.cell_id ? " is-selected" : ""}`}
              onClick={() => onSelect?.(cell)}
            >
              <td className="table__mono">{cell.cell_id}</td>
              <td>
                <StatusBadge status={cell.status} />
              </td>
              <td>
                <div className="meter">
                  <div className="meter__track">
                    <div
                      className="meter__fill"
                      style={{
                        width: `${Math.max(0, Math.min(100, cell.availability ?? 0))}%`,
                        background:
                          cell.status === "healthy"
                            ? "var(--success)"
                            : cell.status === "warning"
                              ? "var(--warning)"
                              : "var(--critical)",
                      }}
                    />
                  </div>
                  <span className="meter__value">
                    {cell.availability === null
                      ? "—"
                      : formatPercent(cell.availability, 1)}
                  </span>
                </div>
              </td>
              <td className="table__num">
                {cell.avg_prb === null ? "—" : formatPercent(cell.avg_prb, 1)}
              </td>
              <td className="table__num">{formatNumber(cell.traffic_gb, 2)} GB</td>
              <td className="table__num">{formatNumber(cell.drop_calls)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default CellTable;
