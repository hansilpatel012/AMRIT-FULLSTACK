import { TOKEN_STORAGE_KEY } from "@/lib/config"

const AUTH_EVENT = "amrit-auth-change"

export function getToken(): string | null {
  if (typeof window === "undefined") return null
  try {
    return window.localStorage.getItem(TOKEN_STORAGE_KEY)
  } catch {
    return null
  }
}

export function setToken(token: string) {
  window.localStorage.setItem(TOKEN_STORAGE_KEY, token)
  window.dispatchEvent(new Event(AUTH_EVENT))
}

export function clearToken() {
  if (typeof window === "undefined") return
  window.localStorage.removeItem(TOKEN_STORAGE_KEY)
  window.dispatchEvent(new Event(AUTH_EVENT))
}

export function subscribeToAuth(callback: () => void) {
  window.addEventListener(AUTH_EVENT, callback)
  window.addEventListener("storage", callback)
  return () => {
    window.removeEventListener(AUTH_EVENT, callback)
    window.removeEventListener("storage", callback)
  }
}
