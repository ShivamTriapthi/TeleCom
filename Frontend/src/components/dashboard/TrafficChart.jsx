import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { formatDateTime, formatDay, formatTime } from "../../utils/formatters";

const PALETTE = {
  accent: "#2563eb",
  success: "#16a34a",
  warning: "#d97706",
  critical: "#dc2626",
  info: "#0891b2",
  slate: "#64748b",
};

/**
 * Custom Recharts tooltip that follows the NOC design language.
 */
const ChartTooltip = ({ active, payload, label, seriesLabel, formatValue }) => {
  if (!active || !payload?.length) return null;
  const color = payload[0]?.color || PALETTE.accent;
  const raw = payload[0]?.value;
  return (
    <div className="chart-tooltip">
      <div className="chart-tooltip__label">{formatDateTime(label)}</div>
      <div className="chart-tooltip__row">
        <span className="chart-tooltip__dot" style={{ background: color }} />
        <span>{seriesLabel}</span>
        <span className="chart-tooltip__value">
          {formatValue ? formatValue(raw) : raw}
        </span>
      </div>
    </div>
  );
};

/**
 * Reusable time-series chart (area or line) for all dashboard trends.
 *
 * @param {{
 *   data: Array<Record<string, any>>,
 *   dataKey: string,
 *   seriesLabel: string,
 *   color?: keyof typeof PALETTE,
 *   type?: "area" | "line",
 *   xKey?: string,
 *   unit?: string,
 *   formatValue?: (value:any) => string,
 *   height?: number,
 * }} props
 */
const TrafficChart = ({
  data = [],
  dataKey,
  seriesLabel,
  color = "accent",
  type = "area",
  xKey = "timestamp",
  formatValue,
  height = 280,
}) => {
  const stroke = PALETTE[color] || PALETTE.accent;
  const gradientId = `grad-${dataKey}-${color}`;

  const multiDay =
    data.length > 1 &&
    new Date(data[0][xKey]).toDateString() !==
      new Date(data[data.length - 1][xKey]).toDateString();

  const tickFormatter = (value) => (multiDay ? formatDay(value) : formatTime(value));

  const ChartComponent = type === "line" ? LineChart : AreaChart;

  return (
    <div className="chart-wrap" style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <ChartComponent
          data={data}
          margin={{ top: 12, right: 16, left: 0, bottom: 4 }}
        >
          <defs>
            <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={stroke} stopOpacity={0.22} />
              <stop offset="100%" stopColor={stroke} stopOpacity={0.01} />
            </linearGradient>
          </defs>
          <CartesianGrid
            stroke="#eef2f7"
            strokeDasharray="4 4"
            vertical={false}
          />
          <XAxis
            dataKey={xKey}
            tickFormatter={tickFormatter}
            tickLine={false}
            axisLine={{ stroke: "#e2e8f0" }}
            minTickGap={36}
            tickMargin={10}
          />
          <YAxis
            tickLine={false}
            axisLine={false}
            width={54}
            tickMargin={6}
          />
          <Tooltip
            cursor={{ stroke: "#cbd5e1", strokeWidth: 1, strokeDasharray: "4 4" }}
            content={
              <ChartTooltip
                seriesLabel={seriesLabel}
                formatValue={formatValue}
              />
            }
          />
          {type === "line" ? (
            <Line
              type="monotone"
              dataKey={dataKey}
              stroke={stroke}
              strokeWidth={2.2}
              dot={false}
              activeDot={{ r: 4, strokeWidth: 2, stroke: "#fff" }}
            />
          ) : (
            <Area
              type="monotone"
              dataKey={dataKey}
              stroke={stroke}
              strokeWidth={2.2}
              fill={`url(#${gradientId})`}
              activeDot={{ r: 4, strokeWidth: 2, stroke: "#fff" }}
            />
          )}
        </ChartComponent>
      </ResponsiveContainer>
    </div>
  );
};

export default TrafficChart;
