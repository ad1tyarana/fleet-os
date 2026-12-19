import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

export const fetchVehicles = async (params = {}) => (await api.get("/vehicles", { params })).data;
export const fetchHealth = async () => (await api.get("/health")).data;
export const fetchEvents = async () => (await api.get("/events")).data;
export const fetchActiveEvents = async () => (await api.get("/events/active")).data;
export const fetchAnalyticsOverview = async () => (await api.get("/analytics/overview")).data;

export default api;
