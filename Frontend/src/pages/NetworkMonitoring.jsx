import { useCallback, useMemo } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  RadioTower,
  Wifi,
  WifiOff,
  XCircle,
} from "lucide-react";

import StatCard from "../components/dashboard/StatCard";
import TrafficChart from "../components/dashboard/TrafficChart";
import NetworkHealth from "../components/dashboard/NetworkHealth";
import LoadingSpinner from "../components/common/LoadingSpinner";
import StateMessage from "../components/common/StateMessage";
import { useNetworkData } from "../hooks/useNetworkData";
import { fetchNetworkHealth, fetchReadings, fetchTrafficTimeseries } from "../services/api";
import {
  buildAvailabilityTimeseries,
  buildHealthDistribution,
  computeAvailability,
  groupReadingsByCell,
} from "../utils/analytics";
import { formatGb, formatNumber, formatPercent } from "../utils/formatters";

const READINGS_LIMIT = 1000;

const NetworkMonitoring = () => {
  const fetchReadingList = useCallback(
    () => fetchReadings({ limit: READINGS_LIMIT }),
    [],
  );
  const networkHealth = useNetworkData(fetchNetworkHealth, { pollMs: 60000 });
  const readings = useNetworkData(fetchReadingList, { pollMs: 60000 });
  const traffic = useNetworkData(fetchTrafficTimeseries, { pollMs: 60000 });

  const readingRows = useMemo(
    () => readings.data?.readings || [],
    [readings.data],
  );

  const derived = useMemo(() => {
    const cells = groupReadingsByCell(readingRows);
    return {
      distribution: buildHealthDistribution(cells),
      availability: computeAvailability(readingRows),
      availabilitySeries: buildAvailabilityTimeseries(readingRows),
    };
  }, [readingRows]);

  const dist = derived.distribution;

  return (
    <div>
      <div className="page-head">
        <div>
          <h1 className="page-head__title">Network Monitoring</h1>
          <p className="page-head__desc">
            Aggregate network health, per-status cell distribution and
            performance trends across the mobile access network.
          </p>
        </div>
      </div>

      <div className="section">
        <div className="grid grid--kpi">
          <StatCard
            label="Total Cells"
            value={networkHealth.data ? formatNumber(networkHealth.data.total_cells) : "—"}
            icon={RadioTower}
            tone="accent"
            trendLabel="Reference cells"
          />
          <StatCard
            label="Healthy"
            value={formatNumber(dist.healthy)}
            icon={CheckCircle2}
            tone="success"
            trendLabel={`${formatPercent(dist.healthy_pct, 0)} of monitored cells`}
          />
          <StatCard
            label="Warning"
            value={formatNumber(dist.warning)}
            icon={AlertTriangle}
            tone="warning"
            trendLabel="Availability 90–98%"
          />
          <StatCard
            label="Critical"
            value={formatNumber(dist.critical)}
            icon={XCircle}
            tone="critical"
            trendLabel="Availability below 90%"
          />
          <StatCard
            label="Offline"
            value={formatNumber(dist.offline)}
            icon={WifiOff}
            tone="critical"
            trendLabel="Zero availability"
          />
          <StatCard
            label="Overall Availability"
            value={derived.availability === null ? "" : formatNumber(derived.availability, 1)}
            unit="%"
            icon={Wifi}
            tone="info"
            unavailable={derived.availability === null}
            unavailableNote="No readings returned by API"
            trendLabel="Across latest readings window"
          />
        </div>
      </div>

      <div className="section">
        <section className="card">
          <div className="card__header">
            <div>
              <div className="card__title">Network Performance Trends</div>
              <div className="card__subtitle">Downlink traffic per interval</div>
            </div>
          </div>
          {traffic.loading ? (
            <LoadingSpinner label="Loading performance data…" />
          ) : traffic.error ? (
            <StateMessage
              variant="error"
              title="Failed to load performance data"
              description={traffic.error.message}
              compact
            />
          ) : !traffic.data?.series?.length ? (
            <StateMessage variant="empty" title="No performance data" compact />
          ) : (
            <TrafficChart
              data={traffic.data.series}
              dataKey="traffic_gb"
              seriesLabel="Traffic"
              color="accent"
              formatValue={(v) => formatGb(v)}
              height={320}
            />
          )}
        </section>
      </div>

      <div className="section">
        <div className="grid grid--2">
          <section className="card">
            <div className="card__header">
              <div>
                <div className="card__title">Network Health Overview</div>
                <div className="card__subtitle">Cell status distribution</div>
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

          <section className="card">
            <div className="card__header">
              <div>
                <div className="card__title">Availability Trend</div>
                <div className="card__subtitle">Derived from avail_sec samples</div>
              </div>
            </div>
            {readings.loading ? (
              <LoadingSpinner label="Loading trend…" />
            ) : readings.error ? (
              <StateMessage
                variant="error"
                title="Failed to load trend"
                description={readings.error.message}
                compact
              />
            ) : !derived.availabilitySeries.length ? (
              <StateMessage variant="empty" title="No availability samples" compact />
            ) : (
              <TrafficChart
                data={derived.availabilitySeries}
                dataKey="availability"
                seriesLabel="Availability"
                color="success"
                formatValue={(v) => formatPercent(v)}
                height={320}
              />
            )}
          </section>
        </div>
      </div>

      <div className="section">
        <div className="inline-note">
          Status counts are computed per cell from the latest KPI readings. The
          API does not expose a site-level inventory endpoint, so healthy /
          warning / critical / offline are reported at cell granularity.
        </div>
      </div>
    </div>
  );
};

export default NetworkMonitoring;
