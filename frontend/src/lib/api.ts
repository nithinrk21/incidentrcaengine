import type {
  DashboardResponse,
  IncidentInvestigationResponse,
  IncidentSummary,
  ListResponse,
  ServiceSummary
} from "../types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function request<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(body.detail ?? "Request failed");
  }
  return response.json() as Promise<T>;
}

export const api = {
  dashboard: () => request<DashboardResponse>("/api/dashboard"),
  incidents: () => request<ListResponse<IncidentSummary>>("/api/incidents"),
  incident: (incidentId: string) => request<IncidentSummary>(`/api/incidents/${incidentId}`),
  investigation: (incidentId: string) =>
    request<IncidentInvestigationResponse>(`/api/incidents/${incidentId}/investigation`),
  services: () => request<ListResponse<ServiceSummary>>("/api/services")
};
