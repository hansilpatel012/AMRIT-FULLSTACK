export type Language = "en" | "hi"

export type RiskLevel = "LOW" | "MODERATE" | "HIGH" | "UNKNOWN"

export interface LoginResponse {
  access_token: string
  token_type: string
}

export interface CurrentUser {
  id?: number | string
  email: string
  full_name?: string | null
  name?: string | null
  username?: string | null
  phone?: string | null
  age?: number | null
  gender?: string | null
  language?: string | null
  location?: string | null
  created_at?: string | null
  [key: string]: unknown
}

/** Raw health record as returned by the backend. Field names are normalized in `normalizeHealthRecord`. */
export interface HealthRecordRaw {
  id?: number | string
  blood_group?: string | null
  allergies?: string | string[] | null
  conditions?: string | string[] | null
  known_conditions?: string | string[] | null
  chronic_conditions?: string | string[] | null
  medical_conditions?: string | string[] | null
  medications?: string | string[] | null
  notes?: string | null
  created_at?: string | null
  updated_at?: string | null
  [key: string]: unknown
}

export interface HealthRecord {
  id?: number | string
  bloodGroup: string | null
  allergies: string[]
  conditions: string[]
  medications: string[]
  notes: string | null
  createdAt: string | null
  updatedAt: string | null
}

export interface HealthRecordInput {
  blood_group: string
  allergies: string
  conditions: string
  notes: string
}

export interface Vaccination {
  id?: number | string
  vaccine_name: string
  vaccination_date: string | null
  status: string
  next_due: string | null
  created_at?: string | null
}

export interface VaccinationInput {
  vaccine_name: string
  vaccination_date: string
  status: string
  next_due?: string
}

export interface ChatAnswer {
  summary?: string
  possible_conditions?: Array<{ name: string; confidence?: number }>
  possible_concerns?: string[]
  severity?: string
  risk_level?: string
  emergency?: boolean
  self_care?: string | string[]
  warning_signs?: string[]
  hospital_guidance?: string
  recovery_timeline?: string
  specialist_consultation?: string
  when_to_seek_care?: string
  next_step?: string
  recommended_next_step?: string
  sources?: Array<string | { title?: string; url?: string; name?: string }>
  disclaimer?: string
  [key: string]: unknown
}

export interface ChatRequest {
  message: string
  language: Language
}

export interface ChatResponse {
  status: string
  message: string
  language: string
  intent?: string
  intent_confidence?: number
  is_emergency?: boolean
  emergency?: boolean
  risk_level?: string
  safety_level?: string
  answer: ChatAnswer | string
  history_id?: number
}

export interface ChatHistoryItem {
  id: number | string
  message: string
  answer: ChatAnswer | null
  answerText: string | null
  language: string | null
  intent: string | null
  riskLevel: RiskLevel
  isEmergency: boolean
  createdAt: string | null
}

export interface VisionResult {
  id?: number | string
  observation: string | null
  possibleConcerns: string[]
  riskLevel: RiskLevel
  nextStep: string | null
  professionalHelp: string | null
  disclaimer: string | null
  createdAt: string | null
  imageUrl?: string | null
}
