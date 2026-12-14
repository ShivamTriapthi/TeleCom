/**
 * Small pill components used across tables, cards and feeds.
 */

/**
 * Generic badge.
 * @param {{ tone?: "critical"|"warning"|"success"|"info"|"neutral"|"accent",
 *           dot?: boolean, children: React.ReactNode }} props
 */
export const Badge = ({ tone = "neutral", dot = true, children }) => (
  <span className={`badge badge--${tone}${dot ? "" : " badge--plain"}`}>
    {children}
  </span>
);

/** Operational status badge (healthy / warning / critical / offline). */
export const StatusBadge = ({ status }) => {
  const map = {
    healthy: { label: "Healthy", tone: "success" },
    warning: { label: "Warning", tone: "warning" },
    critical: { label: "Critical", tone: "critical" },
    offline: { label: "Offline", tone: "critical" },
    unknown: { label: "Unknown", tone: "neutral" },
  };
  const meta = map[status] || map.unknown;
  return <Badge tone={meta.tone}>{meta.label}</Badge>;
};

export default StatusBadge;
