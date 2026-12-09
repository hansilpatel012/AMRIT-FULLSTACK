import { API_BASE_URL } from "@/lib/config"
import { clearToken, getToken, setToken } from "@/lib/token-storage"
import type {
  ChatAnswer,
  ChatHistoryItem,
  ChatRequest,
  ChatResponse,
  CurrentUser,
  HealthRecord,
  HealthRecordInput,
  HealthRecordRaw,
  Language,
  LoginResponse,
  RiskLevel,
  Vaccination,
  VaccinationInput,
  VisionResult,
} from "@/lib/types"

/**
 * All backend paths live here so the integration is easy to adjust.
 * Only endpoints exposed by the AMRIT FastAPI backend are listed.
 */
export const ENDPOINTS = {
  login: "/api/v1/auth/login",
  register: "/api/v1/users/register",
  me: "/api/v1/users/me",
  healthRecords: "/api/v1/health/records",
  vaccinations: "/api/v1/vaccinations/",
  chat: "/api/v1/chat/",
  chatHistory: "/api/v1/chat/history",
  emergency: "/api/v1/emergency/",
  visionAnalyze: "/api/v1/vision/analyze",
  visionHistory: "/api/v1/vision/history",
} as const

/** Multipart field name used when uploading an image for vision analysis. */
const VISION_UPLOAD_FIELD = "image"

export class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.name = "ApiError"
    this.status = status
  }
}

type RequestOptions = Omit<RequestInit, "body"> & {
  body?: BodyInit | Record<string, unknown> | null
  auth?: boolean
  redirectOn401?: boolean
}

function extractDetail(payload: unknown): string | null {
  if (!payload || typeof payload !== "object") return null
  const detail = (payload as { detail?: unknown }).detail
  if (typeof detail === "string") return detail
  if (Array.isArray(detail)) {
    const messages = detail
      .map((item) => {
        if (!item || typeof item !== "object") return null
        const loc = Array.isArray((item as { loc?: unknown[] }).loc)
          ? ((item as { loc: unknown[] }).loc.filter((p) => p !== "body").join(" › ") as string)
          : ""
        const msg = (item as { msg?: string }).msg
        if (!msg) return null
        return loc ? `${loc}: ${msg}` : msg
      })
      .filter(Boolean)
    return messages.length ? messages.join(". ") : null
  }
  const message = (payload as { message?: unknown }).message
  return typeof message === "string" ? message : null
}

function friendlyMessage(status: number, detail: string | null): string {
  switch (status) {
    case 400:
      return detail || "Please check the information you entered and try again."
    case 401:
      return detail || "Your session has expired. Please sign in again."
    case 403:
      return "You don't have permission to access this information."
    case 404:
      return "The requested information could not be found."
    case 422:
      return detail ? `Please correct the following: ${detail}` : "Some fields are invalid."
    case 502:
    case 503:
    case 504:
      return "AI service is temporarily unavailable."
    default:
      if (status >= 500) return "Something went wrong on the server."
      return detail || "Something went wrong. Please try again."
  }
}

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { body, auth = true, redirectOn401 = true, headers, ...rest } = options
  const finalHeaders = new Headers(headers)
  finalHeaders.set("Accept", "application/json")

  let finalBody: BodyInit | undefined
  if (body instanceof FormData || body instanceof URLSearchParams || typeof body === "string") {
    finalBody = body
  } else if (body && typeof body === "object") {
    finalHeaders.set("Content-Type", "application/json")
    finalBody = JSON.stringify(body)
  }

  if (auth) {
    const token = getToken()
    if (token) finalHeaders.set("Authorization", `Bearer ${token}`)
  }

  if (!API_BASE_URL) {
    throw new ApiError("AMRIT backend URL is not configured.", 0)
  }

  let response: Response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...rest,
      headers: finalHeaders,
      body: finalBody,
    })
  } catch {
    throw new ApiError("Unable to connect to AMRIT backend.", 0)
  }

  const contentType = response.headers.get("content-type") || ""
  const payload: unknown = contentType.includes("application/json")
    ? await response.json().catch(() => null)
    : await response.text().catch(() => null)

  if (!response.ok) {
    if (response.status === 401 && auth && redirectOn401) {
      clearToken()
      if (typeof window !== "undefined" && window.location.pathname !== "/login") {
        window.location.href = "/login"
      }
    }
    throw new ApiError(friendlyMessage(response.status, extractDetail(payload)), response.status)
  }

  return payload as T
}

export function getErrorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message
  return "Something went wrong. Please try again."
}

/* ----------------------------- normalizers ----------------------------- */

function toArray<T>(payload: unknown): T[] {
  if (Array.isArray(payload)) return payload as T[]
  if (payload && typeof payload === "object") {
    for (const key of ["items", "data", "results", "records", "history"]) {
      const value = (payload as Record<string, unknown>)[key]
      if (Array.isArray(value)) return value as T[]
    }
  }
  return []
}

function toList(value: unknown): string[] {
  if (!value) return []
  if (Array.isArray(value)) return value.map(String).map((s) => s.trim()).filter(Boolean)
  if (typeof value === "string") {
    return value
      .split(/[,;\n]/)
      .map((s) => s.trim())
      .filter((s) => s && s.toLowerCase() !== "none")
  }
  return []
}

function str(value: unknown): string | null {
  if (typeof value === "string" && value.trim()) return value.trim()
  if (typeof value === "number") return String(value)
  return null
}

export function normalizeRisk(value: unknown): RiskLevel {
  const v = typeof value === "string" ? value.toUpperCase() : ""
  if (v.includes("HIGH") || v.includes("CRITICAL") || v.includes("SEVERE")) return "HIGH"
  if (v.includes("MOD") || v.includes("MEDIUM")) return "MODERATE"
  if (v.includes("LOW") || v.includes("MILD")) return "LOW"
  return "UNKNOWN"
}

export function isEmergencyResponse(res: Pick<ChatResponse, "is_emergency" | "emergency" | "risk_level">) {
  return res.is_emergency === true || res.emergency === true || normalizeRisk(res.risk_level) === "HIGH"
}

export function parseAnswer(answer: unknown): { structured: ChatAnswer | null; text: string | null } {
  if (!answer) return { structured: null, text: null }
  if (typeof answer === "object") {
    const obj = answer as Record<string, unknown>
    if (obj.answer !== undefined && !obj.summary) {
      if (typeof obj.answer === "string") return { structured: null, text: obj.answer }
      if (obj.answer && typeof obj.answer === "object") {
        return { structured: obj.answer as ChatAnswer, text: null }
      }
    }
    return { structured: obj as ChatAnswer, text: null }
  }
  if (typeof answer === "string") {
    try {
      const parsed = JSON.parse(answer)
      if (parsed && typeof parsed === "object") {
        const obj = parsed as Record<string, unknown>
        if (obj.answer !== undefined && !obj.summary) {
          if (typeof obj.answer === "string") return { structured: null, text: obj.answer }
          if (obj.answer && typeof obj.answer === "object") {
            return { structured: obj.answer as ChatAnswer, text: null }
          }
        }
        return { structured: obj as ChatAnswer, text: null }
      }
    } catch {
      /* plain text answer */
    }
    return { structured: null, text: answer }
  }
  return { structured: null, text: String(answer) }
}

function normalizeHealthRecord(raw: HealthRecordRaw): HealthRecord {
  return {
    id: raw.id,
    bloodGroup: str(raw.blood_group),
    allergies: toList(raw.allergies),
    conditions: toList(
      raw.conditions ?? raw.known_conditions ?? raw.chronic_conditions ?? raw.medical_conditions,
    ),
    medications: toList(raw.medications),
    notes: str(raw.notes),
    createdAt: str(raw.created_at),
    updatedAt: str(raw.updated_at) ?? str(raw.created_at),
  }
}

function normalizeChatHistory(raw: Record<string, unknown>, index: number): ChatHistoryItem {
  const rawAnswer = raw.answer ?? raw.response ?? raw.ai_response ?? raw.reply
  const { structured, text } = parseAnswer(rawAnswer)
  return {
    id: (raw.id as number | string) ?? index,
    message: str(raw.message) ?? str(raw.user_message) ?? str(raw.question) ?? str(raw.query) ?? "",
    answer: structured,
    answerText: text,
    language: str(raw.language),
    intent: str(raw.intent),
    riskLevel: normalizeRisk(raw.risk_level ?? structured?.severity),
    isEmergency: raw.is_emergency === true || raw.emergency === true,
    createdAt: str(raw.created_at) ?? str(raw.timestamp),
  }
}

function normalizeVision(raw: Record<string, unknown>): VisionResult {
  const source =
    (raw.analysis && typeof raw.analysis === "object" ? (raw.analysis as Record<string, unknown>) : null) ??
    (raw.result && typeof raw.result === "object" ? (raw.result as Record<string, unknown>) : null) ??
    (raw.answer && typeof raw.answer === "object" ? (raw.answer as Record<string, unknown>) : null) ??
    raw
  const pick = (...keys: string[]) => {
    for (const key of keys) {
      const value = source[key] ?? raw[key]
      const s = str(value)
      if (s) return s
    }
    return null
  }
  const help =
    source.needs_professional_help ??
    source.professional_help ??
    source.seek_professional_help ??
    raw.needs_professional_help ??
    raw.professional_help
  return {
    id: (raw.id ?? raw.analysis_id) as number | string | undefined,
    observation: pick("observation", "observations", "summary", "description"),
    possibleConcerns: toList(source.possible_concerns ?? source.concerns ?? raw.possible_concerns),
    riskLevel: normalizeRisk(source.risk_level ?? raw.risk_level ?? source.severity),
    nextStep: pick("recommended_next_step", "next_step", "recommendation"),
    professionalHelp:
      typeof help === "boolean"
        ? help
          ? "Consulting a qualified healthcare professional is recommended."
          : "Professional consultation is not flagged as urgent, but seek care if symptoms change."
        : str(help) ?? pick("professional_help_recommendation"),
    disclaimer: pick("disclaimer"),
    createdAt: str(raw.created_at) ?? str(raw.timestamp),
    imageUrl: str(raw.image_url),
  }
}

/* ------------------------------- endpoints ------------------------------ */

export async function login(email: string, password: string): Promise<LoginResponse> {
  const form = new URLSearchParams()
  form.set("username", email)
  form.set("password", password)
  try {
    const data = await apiRequest<LoginResponse>(ENDPOINTS.login, {
      method: "POST",
      body: form,
      auth: false,
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    })
    if (!data?.access_token) throw new ApiError("Login failed. No access token returned.", 500)
    setToken(data.access_token)
    return data
  } catch (error) {
    if (error instanceof ApiError && (error.status === 400 || error.status === 401)) {
      throw new ApiError("Invalid email or password. Please try again.", error.status)
    }
    throw error
  }
}

export function getCurrentUser() {
  return apiRequest<CurrentUser>(ENDPOINTS.me)
}

export function updateCurrentUser(input: {
  name?: string
  age?: number | null
  gender?: string | null
  language?: string | null
  location?: string | null
}) {
  return apiRequest<CurrentUser>(ENDPOINTS.me, {
    method: "PUT",
    body: input,
  })
}

export async function getHealthRecords(): Promise<HealthRecord[]> {
  const data = await apiRequest<unknown>(ENDPOINTS.healthRecords)
  let list = toArray<HealthRecordRaw>(data)
  if (!list.length && data && typeof data === "object" && !Array.isArray(data)) {
    const single = data as HealthRecordRaw
    if (single.id !== undefined || single.blood_group !== undefined) list = [single]
  }
  return list
    .map(normalizeHealthRecord)
    .sort((a, b) => (b.updatedAt ?? "").localeCompare(a.updatedAt ?? ""))
}

export function createHealthRecord(input: HealthRecordInput) {
  return apiRequest<HealthRecordRaw>(ENDPOINTS.healthRecords, {
    method: "POST",
    body: {
      blood_group: input.blood_group || null,
      allergies: input.allergies || null,
      conditions: input.conditions || null,
      notes: input.notes || null,
    },
  })
}

export function deleteHealthRecord(id: string | number) {
  return apiRequest<{ message: string; id: number }>(`${ENDPOINTS.healthRecords}/${id}`, {
    method: "DELETE",
  })
}

export async function getVaccinations(): Promise<Vaccination[]> {
  const data = await apiRequest<unknown>(ENDPOINTS.vaccinations)
  return toArray<Vaccination>(data)
}

export function createVaccination(input: VaccinationInput) {
  const body: Record<string, unknown> = {
    vaccine_name: input.vaccine_name,
    vaccination_date: input.vaccination_date,
    status: input.status,
  }
  if (input.next_due) body.next_due = input.next_due
  return apiRequest<Vaccination>(ENDPOINTS.vaccinations, { method: "POST", body })
}

export function sendChatMessage(message: string, language: Language) {
  const body: ChatRequest = { message, language }
  return apiRequest<ChatResponse>(ENDPOINTS.chat, {
    method: "POST",
    body: body as unknown as Record<string, unknown>,
  })
}

export async function getChatHistory(): Promise<ChatHistoryItem[]> {
  const data = await apiRequest<unknown>(ENDPOINTS.chatHistory)
  return toArray<Record<string, unknown>>(data)
    .map(normalizeChatHistory)
    .sort((a, b) => (b.createdAt ?? "").localeCompare(a.createdAt ?? ""))
}

export async function analyzeVision(
  file: File,
  question?: string,
  language?: string
): Promise<VisionResult> {
  const form = new FormData()
  form.append(VISION_UPLOAD_FIELD, file)
  if (question && question.trim()) {
    form.append("question", question.trim())
  }
  if (language) {
    form.append("language", language)
  }
  const data = await apiRequest<Record<string, unknown>>(ENDPOINTS.visionAnalyze, {
    method: "POST",
    body: form,
  })
  return normalizeVision(data ?? {})
}

export async function getVisionHistory(): Promise<VisionResult[]> {
  const data = await apiRequest<unknown>(ENDPOINTS.visionHistory)
  return toArray<Record<string, unknown>>(data)
    .map(normalizeVision)
    .sort((a, b) => (b.createdAt ?? "").localeCompare(a.createdAt ?? ""))
}

export interface EmergencyResponse {
  emergency_detected: boolean
  user_id: number
  message: string
  status: string
  emergency_contacts?: Record<string, string>
}

export function sendEmergencyRequest(message: string, language?: Language) {
  return apiRequest<EmergencyResponse>(ENDPOINTS.emergency, {
    method: "POST",
    body: { message },
  })
}

export interface UserRegisterInput {
  name: string
  email: string
  password: string
  age?: number | null
  gender?: string | null
  language?: string | null
  location?: string | null
}

export function registerUser(input: UserRegisterInput) {
  return apiRequest<CurrentUser>(ENDPOINTS.register, {
    method: "POST",
    body: input as unknown as Record<string, unknown>,
    auth: false,
  })
}
