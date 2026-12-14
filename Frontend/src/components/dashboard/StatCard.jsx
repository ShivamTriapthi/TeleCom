import { TrendingDown, TrendingUp } from "lucide-react";

/**
 * KPI stat card.
 *
 * When `unavailable` is true the card renders a neutral "unavailable" state
 * instead of inventing a value — used for KPIs the current API cannot source.
 */
const StatCard = ({
  label,
  value,
  unit,
  icon: Icon,
  tone = "accent",
  trend,
  trendLabel,
  footnote,
  unavailable = false,
  unavailableNote = "No API endpoint available",
}) => {
  const TrendIcon = trend >= 0 ? TrendingUp : TrendingDown;
  const trendClass =
    trend === undefined || trend === null
      ? ""
      : trend > 0
        ? "stat__trend--up"
        : trend < 0
          ? "stat__trend--down"
          : "stat__trend--flat";

  return (
    <article className="stat">
      <div className="stat__top">
        <span className="stat__label">{label}</span>
        {Icon ? (
          <span className={`stat__icon stat__icon--${tone}`}>
            <Icon size={17} strokeWidth={2} />
          </span>
        ) : null}
      </div>

      {unavailable ? (
        <div className="stat__value stat__value--muted" title={unavailableNote}>
          Unavailable
        </div>
      ) : (
        <div className="stat__value">
          {value}
          {unit ? <span className="stat__unit">{unit}</span> : null}
        </div>
      )}

      <div className="stat__foot">
        {!unavailable && (trend !== undefined && trend !== null) ? (
          <span className={`stat__trend ${trendClass}`}>
            <TrendIcon size={13} strokeWidth={2.4} />
            {Math.abs(trend)}%
          </span>
        ) : null}
        <span>
          {unavailable
            ? unavailableNote
            : trendLabel || footnote || "\u00A0"}
        </span>
      </div>
    </article>
  );
};

export default StatCard;
