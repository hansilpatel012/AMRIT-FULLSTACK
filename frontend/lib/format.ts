import type { CurrentUser } from "@/lib/types"

function toDate(value: string | null | undefined): Date | null {
  if (!value) return null
  const d = new Date(value)
  return Number.isNaN(d.getTime()) ? null : d
}

export function formatDate(value: string | null | undefined, fallback = "—") {
  const d = toDate(value)
  if (!d) return fallback
  return d.toLocaleDateString("en-GB", { day: "2-digit", month: "short", year: "numeric" })
}

export function formatDateTime(value: string | null | undefined, fallback = "—") {
  const d = toDate(value)
  if (!d) return fallback
  return d.toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  })
}

export function formatTime(value: Date | string) {
  const d = typeof value === "string" ? toDate(value) : value
  if (!d) return ""
  return d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" })
}

export function relativeTime(value: string | null | undefined) {
  const d = toDate(value)
  if (!d) return ""
  const diff = Date.now() - d.getTime()
  const minutes = Math.round(diff / 60000)
  if (minutes < 1) return "Just now"
  if (minutes < 60) return `${minutes}m ago`
  const hours = Math.round(minutes / 60)
  if (hours < 24) return `${hours}h ago`
  const days = Math.round(hours / 24)
  if (days < 7) return `${days}d ago`
  return formatDate(value)
}

export function isFutureDate(value: string | null | undefined) {
  const d = toDate(value)
  if (!d) return false
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return d.getTime() >= today.getTime()
}

export function daysUntil(value: string | null | undefined) {
  const d = toDate(value)
  if (!d) return null
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return Math.round((d.getTime() - today.getTime()) / 86400000)
}

export function getDisplayName(user: CurrentUser | undefined | null) {
  if (!user) return ""
  const name = user.full_name || user.name || user.username
  if (name && typeof name === "string") return name
  return user.email ? user.email.split("@")[0] : ""
}

export function getFirstName(user: CurrentUser | undefined | null) {
  const name = getDisplayName(user)
  return name.split(" ")[0] ?? ""
}

export function getInitials(user: CurrentUser | undefined | null) {
  const name = getDisplayName(user)
  if (!name) return "A"
  const parts = name.split(/[\s._-]+/).filter(Boolean)
  return ((parts[0]?.[0] ?? "") + (parts[1]?.[0] ?? "")).toUpperCase() || "A"
}

export function getGreeting(date = new Date()) {
  const h = date.getHours()
  if (h < 12) return "Good morning"
  if (h < 17) return "Good afternoon"
  return "Good evening"
}

export function titleCase(value: string | null | undefined) {
  if (!value) return ""
  return value
    .replace(/[_-]+/g, " ")
    .toLowerCase()
    .replace(/\b\w/g, (c) => c.toUpperCase())
}
