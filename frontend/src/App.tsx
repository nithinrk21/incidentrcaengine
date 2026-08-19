import { useEffect, useState } from "react";
import { BrowserRouter, Link, Route, Routes, useParams } from "react-router-dom";

import { ErrorState, LoadingState } from "./components/StateBlocks";
import { api } from "./lib/api";
import { DashboardPage } from "./pages/DashboardPage";
import { IncidentListPage } from "./pages/IncidentListPage";
import { InvestigationPage } from "./pages/InvestigationPage";
import type { DashboardResponse, IncidentInvestigationResponse, IncidentSummary } from "./types";

function DashboardRoute() {
  const [data, setData] = useState<DashboardResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.dashboard().then(setData).catch((err: Error) => setError(err.message));
  }, []);

  if (error) {
    return <ErrorState title="Dashboard unavailable" description={error} />;
  }
  if (!data) {
    return <LoadingState />;
  }
  return <DashboardPage data={data} />;
}

function IncidentsRoute() {
  const [incidents, setIncidents] = useState<IncidentSummary[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.incidents()
      .then((response) => setIncidents(response.items))
      .catch((err: Error) => setError(err.message));
  }, []);

  if (error) {
    return <ErrorState title="Incident list unavailable" description={error} />;
  }
  if (!incidents) {
    return <LoadingState />;
  }
  return <IncidentListPage incidents={incidents} />;
}

function InvestigationRoute() {
  const { incidentId = "" } = useParams();
  const [data, setData] = useState<IncidentInvestigationResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setData(null);
    setError(null);
    api.investigation(incidentId).then(setData).catch((err: Error) => setError(err.message));
  }, [incidentId]);

  if (error) {
    return <ErrorState title="Investigation unavailable" description={error} />;
  }
  if (!data) {
    return <LoadingState />;
  }
  return <InvestigationPage data={data} />;
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="app-shell">
        <header className="app-header">
          <Link to="/" className="brand">
            <span className="brand__mark">IG</span>
            <div>
              <strong>IncidentGraph</strong>
              <p>Graph-based incident investigation</p>
            </div>
          </Link>
          <nav className="main-nav">
            <Link to="/">Dashboard</Link>
            <Link to="/incidents">Incidents</Link>
          </nav>
        </header>
        <main>
          <Routes>
            <Route path="/" element={<DashboardRoute />} />
            <Route path="/incidents" element={<IncidentsRoute />} />
            <Route path="/incidents/:incidentId" element={<InvestigationRoute />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
