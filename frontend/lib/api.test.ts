import test from "node:test"
import assert from "node:assert/strict"

function createMockWindow() {
  const store = new Map<string, string>()
  const listeners = new Map<string, Set<() => void>>()
  return {
    location: { pathname: "/dashboard", href: "" },
    localStorage: {
      getItem: (k: string) => store.get(k) ?? null,
      setItem: (k: string, v: string) => {
        store.set(k, v)
      },
      removeItem: (k: string) => {
        store.delete(k)
      },
    },
    addEventListener: (name: string, cb: () => void) => {
      if (!listeners.has(name)) listeners.set(name, new Set())
      listeners.get(name)?.add(cb)
    },
    removeEventListener: (name: string, cb: () => void) => {
      listeners.get(name)?.delete(cb)
    },
    dispatchEvent: (ev: { type: string }) => {
      listeners.get(ev.type)?.forEach((cb) => cb())
      return true
    },
  }
}

test("parseAnswer unwraps direct and nested ChatHistory JSON responses", async () => {
  const { parseAnswer, normalizeRisk, isEmergencyResponse } = await import("./api")

  const nested = JSON.stringify({
    answer: { summary: "Viral fever", risk_level: "moderate", self_care: ["Rest"] },
    emergency: false,
    safety_level: "warning",
  })
  const parsedNested = parseAnswer(nested)
  assert.equal(parsedNested.structured?.summary, "Viral fever")
  assert.equal(parsedNested.text, null)

  const plainNested = parseAnswer(JSON.stringify({ answer: "Plain fallback text" }))
  assert.equal(plainNested.structured, null)
  assert.equal(plainNested.text, "Plain fallback text")

  assert.equal(normalizeRisk("high"), "HIGH")
  assert.equal(isEmergencyResponse({ is_emergency: false, emergency: false, risk_level: "high" }), true)
})

test("login, Bearer auth header, vision normalization, and 401 token clearing", async () => {
  const mockWin = createMockWindow()
  Object.assign(globalThis, { window: mockWin, Event: class { constructor(public type: string) {} } })

  const originalFetch = globalThis.fetch
  const calls: Array<{ url: string; authHeader: string | null; method: string }> = []

  globalThis.fetch = (async (input: string | URL | Request, init?: RequestInit) => {
    const url = String(input)
    const headers = new Headers(init?.headers)
    calls.push({ url, authHeader: headers.get("Authorization"), method: init?.method ?? "GET" })

    if (url.endsWith("/api/v1/auth/login")) {
      return new Response(JSON.stringify({ access_token: "jwt-test-token", token_type: "bearer" }), {
        status: 200,
        headers: { "content-type": "application/json" },
      })
    }
    if (url.endsWith("/api/v1/vision/history")) {
      return new Response(
        JSON.stringify({
          status: "success",
          count: 1,
          history: [
            {
              analysis_id: 7,
              observation: "Mild erythema",
              possible_concerns: ["Contact dermatitis"],
              risk_level: "LOW",
              recommended_next_step: "Keep clean",
              needs_professional_help: true,
              timestamp: "2026-12-09T10:00:00Z",
            },
          ],
        }),
        { status: 200, headers: { "content-type": "application/json" } },
      )
    }
    if (url.endsWith("/api/v1/users/me")) {
      return new Response(JSON.stringify({ detail: "Invalid authentication credentials" }), {
        status: 401,
        headers: { "content-type": "application/json" },
      })
    }
    return new Response("{}", { status: 404, headers: { "content-type": "application/json" } })
  }) as typeof fetch

  try {
    const { login, getVisionHistory, getCurrentUser, ApiError } = await import("./api")
    const { getToken } = await import("./token-storage")

    await login("patient@example.com", "Password123!")
    assert.equal(getToken(), "jwt-test-token")

    const visionItems = await getVisionHistory()
    assert.equal(visionItems.length, 1)
    assert.equal(visionItems[0].id, 7)
    assert.equal(visionItems[0].riskLevel, "LOW")
    assert.ok(visionItems[0].professionalHelp?.includes("recommended"))
    assert.equal(calls[1].authHeader, "Bearer jwt-test-token")

    await assert.rejects(() => getCurrentUser(), (err: unknown) => err instanceof ApiError && err.status === 401)
    assert.equal(getToken(), null)
    assert.equal(mockWin.location.href, "/login")
  } finally {
    globalThis.fetch = originalFetch
  }
})
