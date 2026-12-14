import { useCallback, useMemo, useState } from "react";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";

import Sidebar from "./components/common/Sidebar";
import Navbar from "./components/common/Navbar";
import Dashboard from "./pages/Dashboard";
import Incidents from "./pages/Incidents";
import CellMonitoring from "./pages/CellMonitoring";
import SleepingCells from "./pages/SleepingCells";
import NetworkMonitoring from "./pages/NetworkMonitoring";
import { useNetworkData } from "./hooks/useNetworkData";
import { fetchHealth } from "./services/api";

const ROUTE_META = {
  "/": { title: "Dashboard", breadcrumb: "Operations / Overview" },
  "/incidents": { title: "Incidents", breadcrumb: "Operations / Incidents" },
  "/cells": { title: "Cell Monitoring", breadcrumb: "Operations / Cells" },
  "/sleeping-cells": { title: "Sleeping Cells", breadcrumb: "Operations / Sleeping Cells" },
  "/network": { title: "Network Monitoring", breadcrumb: "Operations / Network" },
};

function App() {
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  // Continuous backend connectivity probe for the sidebar indicator.
  const health = useNetworkData(fetchHealth, { pollMs: 30000 });

  const backendStatus = health.error
    ? "disconnected"
    : health.data
      ? "connected"
      : "loading";

  const meta = ROUTE_META[location.pathname] || ROUTE_META["/"];

  const handleRefresh = useCallback(async () => {
    setRefreshing(true);
    setRefreshKey((key) => key + 1);
    await health.reload();
    setTimeout(() => setRefreshing(false), 500);
  }, [health]);

  const breadcrumb = useMemo(
    () =>
      backendStatus === "disconnected"
        ? `${meta.breadcrumb} · API offline`
        : meta.breadcrumb,
    [backendStatus, meta.breadcrumb],
  );

  return (
    <div className="app-shell">
      <Sidebar
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        status={backendStatus}
      />
      {sidebarOpen ? (
        <div className="backdrop" onClick={() => setSidebarOpen(false)} />
      ) : null}

      <div className="app-main">
        <Navbar
          title={meta.title}
          breadcrumb={breadcrumb}
          onMenuClick={() => setSidebarOpen(true)}
          onRefresh={handleRefresh}
          refreshing={refreshing}
        />

        <main className="app-content">
          <div key={refreshKey}>
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/incidents" element={<Incidents />} />
              <Route path="/cells" element={<CellMonitoring />} />
              <Route path="/sleeping-cells" element={<SleepingCells />} />
              <Route path="/network" element={<NetworkMonitoring />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;
