import { clearToken, getToken, subscribeToAuth } from "@/lib/token-storage"

export { login } from "@/lib/api"
export { getToken, clearToken, subscribeToAuth }

export function isAuthenticated(): boolean {
  return Boolean(getToken())
}

export function logout(redirect = true) {
  clearToken()
  if (redirect && typeof window !== "undefined") {
    window.location.href = "/login"
  }
}
