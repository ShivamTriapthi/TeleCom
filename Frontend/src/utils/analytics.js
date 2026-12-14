/**
 * Derived analytics — business logic kept out of presentation components.
 *
 * IMPORTANT: These calculations run on the data returned by the existing API
 * endpoints. The backend exposes raw KPI readings via GET /readings (capped at
 * 1000 rows, newest first). Any metric here is therefore an aggregation of the
 * latest available readings — it is real API data, not generated values.
 */

const INTERVAL_SECONDS = 300; // 5-minute KPI interval (avail_sec is 0-300).
const SECONDS_TO_HOURS = 3600;

/** Sum of available seconds as a 0-100 availability percentage. */
export const computeAvailability = (readings = []) => {
  if (!readings.length) return null;
  const totalAvailable = readings.reduce(
    (sum, row) => sum + (Number(row.avail_sec) || 0),
    0,
  );
  const capacity = readings.length * INTERVAL_SECONDS;
  if (!capacity) return null;
  return (totalAvailable / capacity) * 100;
};

/** Group readings into per-timestamp PRB utilization series. */
export const buildPrbTimeseries = (readings = []) => {
  const buckets = new Map();
  readings.forEach((row) => {
    if (row.prb_util === null || row.prb_util === undefined) return;
    const key = row.ts;
    const entry = buckets.get(key) || { sum: 0, count: 0 };
    entry.sum += Number(row.prb_util) || 0;
    entry.count += 1;
    buckets.set(key, entry);
  });
  return [...buckets.entries()]
    .map(([timestamp, { sum, count }]) => ({
      timestamp,
      prb_util: count ? Number((sum / count).toFixed(2)) : 0,
    }))
    .sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
};

/** Group readings into per-timestamp availability series. */
export const buildAvailabilityTimeseries = (readings = []) => {
  const buckets = new Map();
  readings.forEach((row) => {
    const key = row.ts;
    const entry = buckets.get(key) || { available: 0, count: 0 };
    entry.available += Number(row.avail_sec) || 0;
    entry.count += 1;
    buckets.set(key, entry);
  });
  return [...buckets.entries()]
    .map(([timestamp, { available, count }]) => ({
      timestamp,
      availability: count
        ? Number(((available / (count * INTERVAL_SECONDS)) * 100).toFixed(2))
        : 0,
    }))
    .sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
};

/** Map an availability percentage to a cell operational status. */
export const classifyCellStatus = (availability) => {
  if (availability === null || availability === undefined) return "unknown";
  if (availability <= 0) return "offline";
  if (availability < 90) return "critical";
  if (availability < 98) return "warning";
  return "healthy";
};

/**
 * Aggregate raw readings into per-cell KPI summaries.
 * Note: site_id is not present on readings, so cells are keyed by cell_id only.
 */
export const groupReadingsByCell = (readings = []) => {
  const groups = new Map();
  readings.forEach((row) => {
    if (!row.cell_id) return;
    if (!groups.has(row.cell_id)) groups.set(row.cell_id, []);
    groups.get(row.cell_id).push(row);
  });

  return [...groups.entries()]
    .map(([cellId, rows]) => {
      const availability = computeAvailability(rows);
      const trafficGb = rows.reduce(
        (sum, row) => sum + (Number(row.traffic_gb) || 0),
        0,
      );
      const prbRows = rows.filter(
        (row) => row.prb_util !== null && row.prb_util !== undefined,
      );
      const avgPrb = prbRows.length
        ? prbRows.reduce((sum, row) => sum + Number(row.prb_util), 0) /
          prbRows.length
        : null;
      const dropCalls = rows.reduce(
        (sum, row) => sum + (Number(row.drop_calls) || 0),
        0,
      );
      const rrcConn = rows.reduce(
        (sum, row) => sum + (Number(row.rrc_conn) || 0),
        0,
      );
      const latest = rows.reduce(
        (acc, row) => (!acc || new Date(row.ts) > new Date(acc.ts) ? row : acc),
        null,
      );

      return {
        cell_id: cellId,
        readings_count: rows.length,
        availability,
        status: classifyCellStatus(availability),
        traffic_gb: Number(trafficGb.toFixed(3)),
        avg_prb: avgPrb === null ? null : Number(avgPrb.toFixed(2)),
        drop_calls: dropCalls,
        rrc_conn: rrcConn,
        last_ts: latest?.ts ?? null,
        traffic_per_hour_gb: Number(
          (trafficGb / Math.max(rows.length * (INTERVAL_SECONDS / SECONDS_TO_HOURS), 1)).toFixed(3),
        ),
      };
    })
    .sort((a, b) => (a.availability ?? 100) - (b.availability ?? 100));
};

/** Count cells per operational status. */
export const buildHealthDistribution = (cells = []) => {
  const base = { healthy: 0, warning: 0, critical: 0, offline: 0, unknown: 0 };
  cells.forEach((cell) => {
    base[cell.status] = (base[cell.status] || 0) + 1;
  });
  const total = cells.length;
  return {
    ...base,
    total,
    healthy_pct: total ? (base.healthy / total) * 100 : 0,
  };
};

/**
 * Derive an operational severity tier for an incident.
 * The API exposes no severity field; tier is derived from outage duration.
 */
export const deriveSeverity = (incident) => {
  const duration = Number(incident?.duration_minutes) || 0;
  if (incident?.classification === "unplanned") {
    if (duration >= 60) return "critical";
    if (duration >= 30) return "high";
    return "medium";
  }
  if (duration >= 120) return "high";
  if (duration >= 60) return "medium";
  return "low";
};

export const SEVERITY_META = {
  critical: { label: "Critical", tone: "critical" },
  high: { label: "High", tone: "warning" },
  medium: { label: "Medium", tone: "info" },
  low: { label: "Low", tone: "neutral" },
};

export const STATUS_BADGE = {
  healthy: { label: "Healthy", tone: "success" },
  warning: { label: "Warning", tone: "warning" },
  critical: { label: "Critical", tone: "critical" },
  offline: { label: "Offline", tone: "critical" },
  unknown: { label: "Unknown", tone: "neutral" },
};

/**
 * Build the "recent network activity" feed from the newest readings.
 * Each row is a real KPI sample reported by the network.
 */
export const buildRecentActivity = (readings = [], limit = 8) => {
  return readings
    .slice()
    .sort((a, b) => new Date(b.ts) - new Date(a.ts))
    .slice(0, limit)
    .map((row) => {
      const availability = ((Number(row.avail_sec) || 0) / INTERVAL_SECONDS) * 100;
      const status = classifyCellStatus(availability);
      return {
        id: `${row.cell_id}-${row.ts}`,
        cell_id: row.cell_id,
        ts: row.ts,
        availability,
        status,
        traffic_gb: Number(row.traffic_gb) || 0,
        prb_util: row.prb_util,
      };
    });
};
