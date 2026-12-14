import { useEffect, useState } from "react";
import { Bell, Menu, RefreshCw } from "lucide-react";

const formatClock = (date) =>
  date.toLocaleTimeString("en-GB", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });

const formatDate = (date) =>
  date.toLocaleDateString("en-GB", {
    weekday: "short",
    day: "2-digit",
    month: "short",
    year: "numeric",
  });

/**
 * Sticky top navigation bar: page heading, live clock, refresh and operator.
 */
const Navbar = ({
  title,
  breadcrumb = "Operations / Overview",
  onMenuClick,
  onRefresh,
  refreshing = false,
}) => {
  const [now, setNow] = useState(() => new Date());

  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <header className="navbar">
      <button
        type="button"
        className="navbar__menu"
        onClick={onMenuClick}
        aria-label="Open navigation"
      >
        <Menu size={18} />
      </button>

      <div className="navbar__heading">
        <span className="navbar__title">{title}</span>
        <span className="navbar__breadcrumb">{breadcrumb}</span>
      </div>

      <div className="navbar__spacer" />

      <div className="navbar__right">
        <div className="navbar__clock">
          <span className="navbar__clock-time">{formatClock(now)}</span>
          <span className="navbar__clock-date">{formatDate(now)}</span>
        </div>

        <button
          type="button"
          className="navbar__icon-btn"
          onClick={onRefresh}
          disabled={refreshing}
          aria-label="Refresh data"
          title="Refresh data"
        >
          <RefreshCw size={17} className={refreshing ? "spin" : undefined} />
        </button>

        <button
          type="button"
          className="navbar__icon-btn"
          aria-label="Notifications"
          title="Notifications"
        >
          <Bell size={17} />
        </button>

        <div className="navbar__user">
          <div className="navbar__avatar">NO</div>
          <div className="navbar__user-meta">
            <div className="navbar__user-name">NOC Operator</div>
            <div className="navbar__user-role">Network Operations</div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Navbar;
