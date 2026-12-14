import axios from "axios";

/**
 * Centralized Axios API service for the Telecom Network Monitoring backend.
 *
 * Backend contract (FastAPI, prefix /api/v1) — every endpoint returns the
 * envelope `{ handover_ref, status, message, data }`. These helpers unwrap and
 * return the `data` payload so presentation components never touch transport
 * details.
 *
 * Base URL comes from VITE_API_BASE_URL. In development it defaults to the
 * Vite proxy path (/api/v1 -> http://localhost:8000/api/v1).
 */

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api/v1";

export const apiClient = axios.create({
  baseURL: BASE_URL,
  timeout: 20000,
  headers: { "Content-Type": "application/json" },
});

// Normalize transport / server errors into a consistent shape the UI can render.
const normalizeError = (error) => {
  if (error.response) {
    const { status, data } = error.response;
    const detail = data?.detail ?? data?.message;
    return {
      status,
      message:
        (typeof detail === "string" ? detail : detail?.message) ||
        `Request failed with status ${status}.`,
      isNetworkError: false,
    };
  }
  if (error.request) {
    return {
      status: null,
      message:
        "Cannot reach the API. Confirm the FastAPI backend is running on the configured host.",
      isNetworkError: true,
    };
  }
  return { status: null, message: error.message, isNetworkError: false };
};

apiClient.interceptors.response.use(
  (response) => response,
  (error) => Promise.reject(normalizeError(error)),
);

/** Unwrap the standard API envelope and return its `data` payload. */
const unwrap = (response) => response.data?.data ?? {};

/* --------------------------------- Endpoints -------------------------------- */

/** GET /health — application + MongoDB connectivity. */
export const fetchHealth = async () =>
  unwrap(await apiClient.get("/health"));

/** GET /metrics/summary — aggregate network KPI summary. */
export const fetchMetricsSummary = async () =>
  unwrap(await apiClient.get("/metrics/summary"));

/** GET /network/health — cell / reading / incident counts. */
export const fetchNetworkHealth = async () =>
  unwrap(await apiClient.get("/network/health"));

/** GET /network/traffic-timeseries — traffic aggregated per interval. */
export const fetchTrafficTimeseries = async () =>
  unwrap(await apiClient.get("/network/traffic-timeseries"));

/**
 * GET /incidents — detected incidents.
 * @param {{ classification?: "planned"|"unplanned", limit?: number }} params
 */
export const fetchIncidents = async (params = {}) =>
  unwrap(await apiClient.get("/incidents", { params }));

/**
 * GET /readings — raw KPI readings, newest first (backend caps limit at 1000).
 * @param {{ cell_id?: string, limit?: number }} params
 */
export const fetchReadings = async (params = {}) =>
  unwrap(await apiClient.get("/readings", { params }));

/** POST /ingestion/run — trigger the CSV ingestion + detection pipeline. */
export const runIngestion = async () =>
  unwrap(await apiClient.post("/ingestion/run"));

export const API_BASE_URL = BASE_URL;
