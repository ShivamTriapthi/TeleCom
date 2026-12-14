/**
 * Presentation-only formatters. Keep business calculations in analytics.js.
 */

const BYTES_PER_GB = 1_000_000_000;

/** Format a number with thousands separators. */
export const formatNumber = (value, digits = 0) => {
  const num = Number(value);
  if (!Number.isFinite(num)) return "—";
  return num.toLocaleString("en-US", {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
};

/** Format bytes into a compact GB / TB string. */
export const formatBytes = (bytes) => {
  const num = Number(bytes);
  if (!Number.isFinite(num) || num === 0) return "0 GB";
  const gb = num / BYTES_PER_GB;
  if (gb >= 1000) return `${formatNumber(gb / 1000, 2)} TB`;
  if (gb >= 1) return `${formatNumber(gb, 2)} GB`;
  return `${formatNumber(num / 1_000_000, 2)} MB`;
};

/** Format a value already expressed in gigabytes. */
export const formatGb = (gb, digits = 2) => {
  const num = Number(gb);
  if (!Number.isFinite(num)) return "—";
  if (num >= 1000) return `${formatNumber(num / 1000, 2)} TB`;
  return `${formatNumber(num, digits)} GB`;
};

/** Format a 0-100 value as a percentage. */
export const formatPercent = (value, digits = 1) => {
  const num = Number(value);
  if (!Number.isFinite(num)) return "—";
  return `${formatNumber(num, digits)}%`;
};

/** Full date + time in the viewer's locale. */
export const formatDateTime = (iso) => {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";
  return date.toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
};

/** Short time only (HH:MM) for chart axes / compact cells. */
export const formatTime = (iso) => {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";
  return date.toLocaleTimeString("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
  });
};

/** Short day + month, e.g. "07 Dec". */
export const formatDay = (iso) => {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";
  return date.toLocaleDateString("en-GB", { day: "2-digit", month: "short" });
};

/** Human relative time, e.g. "12m ago". */
export const formatRelativeTime = (iso) => {
  if (!iso) return "—";
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return "—";
  const diff = Date.now() - date.getTime();
  const mins = Math.round(diff / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hours = Math.round(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.round(hours / 24);
  return `${days}d ago`;
};

/** Duration in minutes → "1h 20m". */
export const formatDuration = (minutes) => {
  const num = Number(minutes);
  if (!Number.isFinite(num)) return "—";
  if (num < 60) return `${formatNumber(num)}m`;
  const hours = Math.floor(num / 60);
  const rest = num % 60;
  return rest ? `${hours}h ${rest}m` : `${hours}h`;
};
