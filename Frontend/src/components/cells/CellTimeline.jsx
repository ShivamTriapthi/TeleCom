import TrafficChart from "../dashboard/TrafficChart";
import StateMessage from "../common/StateMessage";
import { StatusBadge } from "../common/StatusBadge";
import {
  formatDateTime,
  formatGb,
  formatNumber,
  formatPercent,
} from "../../utils/formatters";

/**
 * Per-cell KPI detail: summary metrics plus a traffic timeline built from that
 * cell's recent readings.
 *
 * @param {{ cell: object, readings: Array<Record<string, any>> }} props
 */
const CellTimeline = ({ cell, readings = [] }) => {
  if (!cell) {
    return (
      <StateMessage
        variant="info"
        title="No cell selected"
        description="Select a cell from the inventory to inspect its KPI timeline."
        compact
      />
    );
  }

  const series = readings
    .slice()
    .sort((a, b) => new Date(a.ts) - new Date(b.ts))
    .map((row) => ({ timestamp: row.ts, traffic_gb: Number(row.traffic_gb) || 0 }));

  const metrics = [
    { label: "Availability", value: formatPercent(cell.availability, 2) },
    { label: "Avg PRB utilization", value: cell.avg_prb === null ? "—" : formatPercent(cell.avg_prb, 2) },
    { label: "Total traffic", value: formatGb(cell.traffic_gb) },
    { label: "Traffic / hour", value: formatGb(cell.traffic_per_hour_gb) },
    { label: "Drop calls", value: formatNumber(cell.drop_calls) },
    { label: "RRC connections", value: formatNumber(cell.rrc_conn) },
  ];

  return (
    <div className="detail-panel">
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 12 }}>
        <div>
          <div className="table__mono" style={{ fontSize: 16 }}>{cell.cell_id}</div>
          <div className="text-faint" style={{ fontSize: 11.5, marginTop: 2 }}>
            Last reported {formatDateTime(cell.last_ts)}
          </div>
        </div>
        <StatusBadge status={cell.status} />
      </div>

      <div className="kv-grid">
        {metrics.map(({ label, value }) => (
          <div className="kv" key={label}>
            <div className="kv__label">{label}</div>
            <div className="kv__value">{value}</div>
          </div>
        ))}
      </div>

      <div>
        <div className="section__title" style={{ fontSize: 13, marginBottom: 8 }}>
          Traffic timeline
        </div>
        {series.length ? (
          <TrafficChart
            data={series}
            dataKey="traffic_gb"
            seriesLabel="Traffic"
            color="accent"
            height={220}
            formatValue={(v) => formatGb(v)}
          />
        ) : (
          <StateMessage
            variant="empty"
            title="No readings for this cell"
            description="GET /readings returned no samples for the current window."
            compact
          />
        )}
      </div>
    </div>
  );
};

export default CellTimeline;
