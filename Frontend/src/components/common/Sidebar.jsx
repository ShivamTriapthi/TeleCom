import { NavLink } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  LayoutDashboard,
  Moon,
  RadioTower,
  Signal,
  X,
} from "lucide-react";

const NAV_ITEMS = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/incidents", label: "Incidents", icon: AlertTriangle },
  { to: "/cells", label: "Cell Monitoring", icon: RadioTower },
  { to: "/sleeping-cells", label: "Sleeping Cells", icon: Moon },
  { to: "/network", label: "Network Monitoring", icon: Activity },
];

/**
 * Fixed enterprise sidebar with responsive off-canvas behaviour.
 * @param {{ open: boolean, onClose: () => void, status?: "connected"|"disconnected"|"loading" }} props
 */
const Sidebar = ({ open, onClose, status = "loading" }) => {
  const statusText = {
    connected: "Backend connected",
    disconnected: "Backend unreachable",
    loading: "Checking backend…",
  }[status];

  const statusColor = {
    connected: "var(--success)",
    disconnected: "var(--critical)",
    loading: "var(--slate-400)",
  }[status];

  return (
    <aside className={`sidebar${open ? " is-open" : ""}`}>
      <div className="sidebar__brand">
        <div className="sidebar__logo">
          <Signal size={20} strokeWidth={2.2} />
        </div>
        <div>
          <div className="sidebar__title">Telecom NOC</div>
          <div className="sidebar__subtitle">Network Operations</div>
        </div>
        <button
          type="button"
          className="sidebar__close"
          onClick={onClose}
          aria-label="Close navigation"
        >
          <X size={18} />
        </button>
      </div>

      <div className="sidebar__section">Monitoring</div>
      <nav className="sidebar__nav">
        {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
          <NavLink
            key={to}
            to={to}
            end={end}
            className={({ isActive }) =>
              `sidebar__link${isActive ? " is-active" : ""}`
            }
            onClick={onClose}
          >
            <Icon size={18} strokeWidth={2} />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar__footer">
        <div className="sidebar__status">
          <span
            style={{
              width: 8,
              height: 8,
              borderRadius: 999,
              background: statusColor,
              boxShadow: `0 0 0 3px ${statusColor}22`,
            }}
          />
          {statusText}
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
