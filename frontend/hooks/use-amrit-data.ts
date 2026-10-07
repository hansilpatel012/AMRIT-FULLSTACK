"use client"

import useSWR from "swr"
import {
  getChatHistory,
  getCurrentUser,
  getHealthRecords,
  getVaccinations,
  getVisionHistory,
} from "@/lib/api"

const options = { revalidateOnFocus: false, shouldRetryOnError: false }

export const SWR_KEYS = {
  user: "amrit/user",
  healthRecords: "amrit/health-records",
  vaccinations: "amrit/vaccinations",
  chatHistory: "amrit/chat-history",
  visionHistory: "amrit/vision-history",
} as const

export function useCurrentUser() {
  return useSWR(SWR_KEYS.user, getCurrentUser, options)
}

export function useHealthRecords() {
  return useSWR(SWR_KEYS.healthRecords, getHealthRecords, options)
}

export function useVaccinations() {
  return useSWR(SWR_KEYS.vaccinations, getVaccinations, options)
}

export function useChatHistory() {
  return useSWR(SWR_KEYS.chatHistory, getChatHistory, options)
}

export function useVisionHistory() {
  return useSWR(SWR_KEYS.visionHistory, getVisionHistory, options)
}
