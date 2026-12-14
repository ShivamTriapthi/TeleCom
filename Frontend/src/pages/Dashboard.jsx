import { useCallback, useMemo } from "react";
import {
  AlertTriangle,
  Clock,
  Database,
  Gauge,
  Moon,
  RadioTower,
  ShieldAlert,
  Wifi,
  Zap,
} from "lucide-react";

import StatCard from "../components/dashboard/StatCard";
import TrafficChart from "../components/dashboard/TrafficChart";
import NetworkHealth from "../components/dashboard/NetworkHealth";
import IncidentTable from "../components/incidents/IncidentTable";
import LoadingSpinner from "../components/common/LoadingSpinner";
import StateMessage from "../components/common/StateMessage";
import { Badge } from "../components/common/StatusBadge";
import { useNetworkData } from "../hooks/useNetworkData";
import {
  fetchIncidents,
  fetchMetricsSummary,
  fetchNetworkHealth,
  fetchReadings,
  fetchTrafficTimeseries,
} from "../services/api";
import {
  buildAvailabilityTimeseries,
  buildHealthDistribution,
  buildPrbTimeseries,
  buildRecentActivity,
  computeAvailability,
  deriveSeverity,
  groupReadingsByCell,
  SEVERITY_META,
} from "../utils/analytics";
import {
  formatGb,
  formatNumber,
  formatPercent,
  formatRelativeTime,
} from "../utils/formatters";

const READINGS_LIMIT = 1000;

/** Card shell that renders loading / error / empty states consistently. */
const ChartCard = ({ title, subtitle, loading, error, empty, emptyNote, children }) => (
  <section className="card">
    <div className="card__header">
      <div>
        <div className="card__title">{title}</div>
        {subtitle ? <div className="card__subtitle">{subtitle}</div> : null}
      </div>
    </div>
    {loading ? (
      <LoadingSpinner label="Loading series…" />
    ) : error ? (
      <StateMessage variant="error" title="Failed to load" description={error.message} compact />
    ) : empty ? (
      <StateMessage variant="empty" title="No data" description={emptyNote} compact />
    ) : (
      children
    )}
  </section>
);

const Dashboard = () => {
  const fetchIncidentList = useCallback(() => fetchIncidents({ limit: 200 }), []);
  const fetchReadingList = useCallback(
    () => fetchReadings({ limit: READINGS_LIMIT }),
    [],
  );

  const metrics = useNetworkData(fetchMetricsSummary, { pollMs: 60000 });
  const networkHealth = useNetworkData(fetchNetworkHealth, { pollMs: 60000 });
  const traffic = useNetworkData(fetchTrafficTimeseries, { pollMs: 60000 });
  const incidents = useNetworkData(fetchIncidentList, { pollMs: 60000 });
  const readings = useNetworkData(fetchReadingList, { pollMs: 60000 });

  const readingRows = useMemo(
    () => readings.data?.readings || [],
    [readings.data],
  );
  const incidentRows = useMemo(
    () => incidents.data?.incidents || [],
    [incidents.data],
  );

  const derived = useMemo(() => {
    const cells = groupReadingsByCell(readingRows);
    return {
      availability: computeAvailability(readingRows),
      distribution: buildHealthDistribution(cells),
      prbSeries: buildPrbTimeseries(readingRows),
      availabilitySeries: buildAvailabilityTimeseries(readingRows),
      activity: buildRecentActivity(readingRows, 7),
    };
  }, [readingRows]);

  const criticalAlerts = useMemo(
    () =>
      incidentRows
        .filter((row) => ["critical", "high"].includes(deriveSeverity(row)))
        .slice(0, 6),
    [incidentRows],
  );

  const m = metrics.data;
  const trafficSeries = traffic.data?.series || [];

  return (
    <div>
      <div className="page-head">
        <div>
          <h1 className="page-head__title">Network Operations Dashboard</h1>
          <p className="page-head__desc">
            Real-time health, traffic and incident posture for the mobile access
            network. Values are sourced from live API endpoints.
          </p>
        </div>
      </div>

      {/* ---------------------------- KPI cards ---------------------------- */}
      <div className="section">
        <div className="grid grid--kpi">
          <StatCard
            label="Network Availability"
            value={derived.availability === null ? "" : formatNumber(derived.availability, 1)}
            unit="%"
            icon={Wifi}
            tone="success"
            unavailable={derived.availability === null}
            unavailableNote="No readings returned by API"
            trendLabel={`${formatNumber(readingRows.length)} KPI samples analysed`}
          />
          <StatCard
            label="Total Cell Sites"
            value={networkHealth.data ? formatNumber(networkHealth.data.total_cells) : "—"}
            icon={RadioTower}
            tone="accent"
            trendLabel="Distinct cells in reference data"
          />
          <StatCard
            label="Active Incidents"
            value={m ? formatNumber(m.total_incidents) : "—"}
            icon={AlertTriangle}
            tone="warning"
            trendLabel="Detected incidents (no resolution state in API)"
          />
          <StatCard
            label="Critical Incidents"
            value={m ? formatNumber(m.unplanned_incidents) : "—"}
            icon={Zap}
            tone="critical"
            trendLabel="Unplanned classification (severity derived)"
          />
          <StatCard
            label="Average Latency"
            icon={Clock}
            tone="neutral"
            unavailable
            unavailableNote="No latency field in API"
          />
          <StatCard
            label="PRB Utilization"
            value={m ? formatNumber(m.average_prb, 2) : "—"}
            unit="%"
            icon={Gauge}
            tone="accent"
            trendLabel="Network average PRB utilisation"
          />
          <StatCard
            label="Total Network Traffic"
            value={m ? formatGb(m.total_traffic_gb, 1) : "—"}
            icon={Database}
            tone="info"
            trendLabel="Aggregated DL traffic"
          />
          <StatCard
            label="Sleeping Cells"
            icon={Moon}
            tone="neutral"
            unavailable
            unavailableNote="No detection endpoint"
          />
        </div>
      </div>

      {/* ----------------------------- Charts ----------------------------- */}
      <div className="section">
        <div className="grid grid--2">
          <ChartCard
            title="Network Traffic Over Time"
            subtitle="Downlink traffic aggregated per interval"
            loading={traffic.loading}
            error={traffic.error}
            empty={!trafficSeries.length}
            emptyNote="GET /network/traffic-timeseries returned an empty series."
          >
            <TrafficChart
              data={trafficSeries}
              dataKey="traffic_gb"
              seriesLabel="Traffic"
              color="accent"
              formatValue={(v) => formatGb(v)}
            />
          </ChartCard>

          <ChartCard
            title="Latency Trends"
            subtitle="Round-trip latency across the access network"
            error={null}
            loading={false}
            empty
            emptyNote="The backend KPI model has no latency field, so this chart cannot be sourced yet. Add a latency column + endpoint to populate it."
          >
            <span />
          </ChartCard>

          <ChartCard
            title="PRB Utilization"
            subtitle="Average physical resource block usage per interval"
            loading={readings.loading}
            error={readings.error}
            empty={!derived.prbSeries.length}
            emptyNote="No PRB samples in the latest readings window."
          >
            <TrafficChart
              data={derived.prbSeries}
              dataKey="prb_util"
              seriesLabel="PRB utilisation"
              color="warning"
              type="line"
              formatValue={(v) => formatPercent(v)}
            />
          </ChartCard>

          <ChartCard
            title="Network Availability"
            subtitle="Cell availability derived from avail_sec samples"
            loading={readings.loading}
            error={readings.error}
            empty={!derived.availabilitySeries.length}
            emptyNote="No availability samples in the latest readings window."
          >
            <TrafficChart
              data={derived.availabilitySeries}
              dataKey="availability"
              seriesLabel="Availability"
              color="success"
              formatValue={(v) => formatPercent(v)}
            />
          </ChartCard>
        </div>
      </div>

      {/* ----------------------- Incidents + health ----------------------- */}
      <div className="section">
        <div className="grid grid--2-1">
          <section className="card">
            <div className="card__header">
              <div>
                <div className="card__title">Recent Incidents</div>
                <div className="card__subtitle">Latest detected outages</div>
              </div>
              <span className="card__action">
                {incidents.data ? `${incidents.data.count} total` : ""}
              </span>
            </div>
            {incidents.loading ? (
              <LoadingSpinner label="Loading incidents…" />
            ) : incidents.error ? (
              <StateMessage
                variant="error"
                title="Failed to load incidents"
                description={incidents.error.message}
                compact
              />
            ) : !incidentRows.length ? (
              <StateMessage variant="empty" title="No incidents detected" compact />
            ) : (
              <IncidentTable incidents={incidentRows.slice(0, 6)} />
            )}
          </section>

          <section className="card">
            <div className="card__header">
              <div>
                <div className="card__title">Network Health Overview</div>
                <div className="card__subtitle">Derived from latest readings</div>
              </div>
            </div>
            <div className="card__body">
              {readings.loading ? (
                <LoadingSpinner label="Computing health…" />
              ) : readings.error ? (
                <StateMessage
                  variant="error"
                  title="Health unavailable"
                  description={readings.error.message}
                  compact
                />
              ) : (
                <NetworkHealth
                  distribution={derived.distribution}
                  availability={derived.availability}
                />
              )}
            </div>
          </section>
        </div>
      </div>

      {/* ------------------------ Activity + alerts ------------------------ */}
      <div className="section">
        <div className="grid grid--2">
          <section className="card">
            <div className="card__header">
              <div>
                <div className="card__title">Recent Network Activity</div>
                <div className="card__subtitle">Newest KPI samples from the network</div>
              </div>
            </div>
            <div className="card__body card__body--flush">
              {readings.loading ? (
                <LoadingSpinner label="Loading activity…" />
              ) : derived.activity.length ? (
                <div className="feed">
                  {derived.activity.map((item) => (
                    <div className="feed__item" key={item.id}>
                      <div
                        className={`feed__icon feed__icon--${
                          item.status === "healthy"
                            ? "success"
                            : item.status === "warning"
                              ? "warning"
                              : "critical"
                        }`}
                      >
                        <RadioTower size={16} />
                      </div>
                      <div className="feed__body">
                        <div className="feed__title">
                          {item.cell_id} reported {formatPercent(item.availability, 0)} availability
                        </div>
                        <div className="feed__meta">
                          <span>{formatGb(item.traffic_gb)}</span>
                          <span>·</span>
                          <span>
                            PRB {item.prb_util === null ? "—" : formatPercent(item.prb_util, 1)}
                          </span>
                        </div>
                      </div>
                      <span className="feed__time">{formatRelativeTime(item.ts)}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <StateMessage variant="empty" title="No recent activity" compact />
              )}
            </div>
          </section>

          <section className="card">
            <div className="card__header">
              <div>
                <div className="card__title">Critical Alerts</div>
                <div className="card__subtitle">High-impact unplanned outages</div>
              </div>
              <Badge tone="critical" dot={false}>
                {criticalAlerts.length}
              </Badge>
            </div>
            <div className="card__body card__body--flush">
              {incidents.loading ? (
                <LoadingSpinner label="Loading alerts…" />
              ) : criticalAlerts.length ? (
                <div className="feed">
                  {criticalAlerts.map((row) => {
                    const meta = SEVERITY_META[deriveSeverity(row)];
                    return (
                      <div className="feed__item" key={`${row.cell_id}-${row.start_ts}`}>
                        <div className="feed__icon feed__icon--critical">
                          <ShieldAlert size={16} />
                        </div>
                        <div className="feed__body">
                          <div className="feed__title">
                            {row.cell_id} · {meta.label} severity
                          </div>
                          <div className="feed__meta">
                            <span>Site {row.site_id || "—"}</span>
                            <span>·</span>
                            <span>{row.duration_minutes} min outage</span>
                          </div>
                        </div>
                        <span className="feed__time">{formatRelativeTime(row.start_ts)}</span>
                      </div>
                    );
                  })}
                </div>
              ) : (
                <StateMessage variant="empty" title="No critical alerts" compact />
              )}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
