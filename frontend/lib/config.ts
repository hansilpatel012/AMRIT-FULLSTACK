const rawApiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL?.trim()

export const API_BASE_URL = (
  rawApiBaseUrl ||
  (process.env.NODE_ENV === "production" ? "" : "http://127.0.0.1:8000")
).replace(/\/+$/, "")

/**
 * Optional demo flag. OFF by default. It only surfaces a visual "Demo" badge —
 * AMRIT never fabricates backend data, even when this is enabled.
 */
export const DEMO_MODE = process.env.NEXT_PUBLIC_DEMO_MODE === "true"

export const TOKEN_STORAGE_KEY = "amrit_access_token"
export const LANGUAGE_STORAGE_KEY = "amrit_language"
