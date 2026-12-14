import { formatPercent, formatNumber } from "../../utils/formatters";

const SEGMENTS = [
  { key: "healthy", label: "Healthy", color: "var(--success)" },
  { key: "warning", label: "Warning", color: "var(--warning)" },
  { key: "critical", label: "Critical", color: "var(--critical)" },
  { key: "offline", label: "Offline", color: "#7f1d1d" },
];

const Ring = ({ value }) => {
  const radius = 52;
  const circumference = 2 * Math.PI * radius;
  const pct = Math.max(0, Math.min(100, value ?? 0));
  const offset = circumference * (1 - pct / 100);

  return (
    <svg width="132" height="132" viewBox="0 0 132 132">
      <circle
        cx="66"
        cy="66"
        r={radius}
        fill="none"
        stroke="#eef2f7"
        strokeWidth="11"
      />
      <circle
        cx="66"
        cy="66"
        r={radius}
        fill="none"
        stroke="var(--accent)"
        strokeWidth="11"
        strokeLinecap="round"
        strokeDasharray={circumference}
        strokeDashoffset={offset}
        transform="rotate(-90 66 66)"
        style={{ transition: "stroke-dashoffset 0.6s ease" }}
      />
    </svg>
  );
};

/**
 * Network Health Overview: overall availability ring + status distribution.
 *
 * @param {{
 *   distribution: { healthy:number, warning:number, critical:number, offline:number, total:number },
 *   availability: number|null,
 * }} props
 */
const NetworkHealth = ({ distribution, availability }) => {
  const total = distribution?.total || 0;

  return (
    <div className="detail-panel">
      <div className="ring">
        <div style={{ position: "relative" }}>
          <Ring value={availability} />
          <div
            style={{
              position: "absolute",
              inset: 0,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <div className="ring__value">
              {availability === null || availability === undefined
                ? "—"
                : formatPercent(availability, 1).replace("%", "")}
              <span>%</span>
            </div>
          </div>
        </div>
        <div className="ring__label">Overall cell availability</div>
      </div>

      <div className="health-list">
        {SEGMENTS.map(({ key, label, color }) => {
          const count = distribution?.[key] || 0;
          const pct = total ? (count / total) * 100 : 0;
          return (
            <div className="health-row" key={key}>
              <div className="health-row__top">
                <span className="health-row__label">
                  <span className="health-row__dot" style={{ background: color }} />
                  {label}
                </span>
                <span className="health-row__count">
                  {formatNumber(count)}{" "}
                  <span>/ {formatNumber(total)} cells</span>
                </span>
              </div>
              <div className="health-bar">
                <div
                  className="health-bar__fill"
                  style={{ width: `${pct}%`, background: color }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export default NetworkHealth;
