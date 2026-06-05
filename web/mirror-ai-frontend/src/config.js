// BIRANJE API ENDPOINT-a
const DEFAULT_API_BASE =
  window.location.hostname === "localhost"
    ? // ? "https://api.maskkingsrbija.com"
      "http://localhost:8000"
    : "https://api.maskkingsrbija.com";

// .env override ako želiš:
export const API_BASE_URL =
  process.env.REACT_APP_API_BASE_URL || DEFAULT_API_BASE;

// WS baza – https → wss, http → ws
export const WS_BASE_URL = API_BASE_URL.replace(/^http/, "ws");

// SVI ENDPOINTI NA JEDNOM MESTU
export const ENDPOINTS = {
  TOKEN: `${API_BASE_URL}/token`,
  DG_TOKEN: `${API_BASE_URL}/dg-token`,
  INGEST: `${API_BASE_URL}/memory/ingest`,
  ANALYZE: `${API_BASE_URL}/memory/analyze`,
  CLASSIFY_WS: `${WS_BASE_URL}/ws/classify`,
};
