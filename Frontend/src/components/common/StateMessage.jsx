import { AlertCircle, AlertTriangle, Inbox, Info } from "lucide-react";

/**
 * Unified empty / error / unavailable state.
 *
 * @param {{
 *   variant?: "empty"|"error"|"info"|"unavailable",
 *   title: string,
 *   description?: string,
 *   action?: React.ReactNode,
 *   compact?: boolean,
 * }} props
 */
const VARIANTS = {
  empty: { Icon: Inbox, iconTone: "" },
  error: { Icon: AlertCircle, iconTone: "state__icon--critical" },
  unavailable: { Icon: AlertTriangle, iconTone: "state__icon--warning" },
  info: { Icon: Info, iconTone: "" },
};

const StateMessage = ({
  variant = "empty",
  title,
  description,
  action,
  compact = false,
}) => {
  const { Icon, iconTone } = VARIANTS[variant] || VARIANTS.empty;
  return (
    <div className={`state${compact ? " state--inline" : ""}`}>
      <div className={`state__icon ${iconTone}`}>
        <Icon size={22} strokeWidth={1.9} />
      </div>
      <div className="state__title">{title}</div>
      {description ? <p className="state__desc">{description}</p> : null}
      {action}
    </div>
  );
};

export default StateMessage;
