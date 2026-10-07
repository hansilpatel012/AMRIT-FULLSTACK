"use client"

import { createContext, useCallback, useContext, useMemo, useRef, useState } from "react"
import { mutate } from "swr"
import { getErrorMessage, isEmergencyResponse, normalizeRisk, parseAnswer, sendChatMessage } from "@/lib/api"
import type { ChatAnswer, Language, RiskLevel } from "@/lib/types"
import { SWR_KEYS } from "@/hooks/use-amrit-data"

export type ChatTurn =
  | { id: string; role: "user"; content: string; createdAt: Date }
  | {
      id: string
      role: "assistant"
      createdAt: Date
      answer: ChatAnswer | null
      text: string | null
      riskLevel: RiskLevel
      isEmergency: boolean
      intent: string | null
      intentConfidence: number | null
      language: string | null
    }
  | { id: string; role: "error"; content: string; retryMessage: string; createdAt: Date }

interface ChatContextValue {
  turns: ChatTurn[]
  pending: boolean
  send: (message: string, language: Language) => Promise<void>
  retry: (language: Language) => void
  reset: () => void
}

const ChatContext = createContext<ChatContextValue | null>(null)

let counter = 0
const nextId = () => `turn-${Date.now()}-${counter++}`

export function ChatProvider({ children }: { children: React.ReactNode }) {
  const [turns, setTurns] = useState<ChatTurn[]>([])
  const [pending, setPending] = useState(false)
  const pendingRef = useRef(false)

  const send = useCallback(async (message: string, language: Language) => {
    const trimmed = message.trim()
    if (!trimmed || pendingRef.current) return
    pendingRef.current = true
    setPending(true)
    setTurns((prev) => [
      ...prev.filter((t) => t.role !== "error"),
      { id: nextId(), role: "user", content: trimmed, createdAt: new Date() },
    ])
    try {
      const res = await sendChatMessage(trimmed, language)
      const { structured, text } = parseAnswer(res.answer)
      setTurns((prev) => [
        ...prev,
        {
          id: nextId(),
          role: "assistant",
          createdAt: new Date(),
          answer: structured,
          text: text ?? (structured ? null : res.message ?? null),
          riskLevel: normalizeRisk(res.risk_level),
          isEmergency: isEmergencyResponse(res),
          intent: res.intent ?? null,
          intentConfidence: typeof res.intent_confidence === "number" ? res.intent_confidence : null,
          language: res.language ?? null,
        },
      ])
      mutate(SWR_KEYS.chatHistory)
    } catch (error) {
      setTurns((prev) => [
        ...prev,
        { id: nextId(), role: "error", content: getErrorMessage(error), retryMessage: trimmed, createdAt: new Date() },
      ])
    } finally {
      pendingRef.current = false
      setPending(false)
    }
  }, [])

  const retry = useCallback(
    (language: Language) => {
      const last = turns[turns.length - 1]
      if (!last || last.role !== "error") return
      setTurns((prev) => {
        const copy = prev.slice(0, -1)
        if (copy[copy.length - 1]?.role === "user") copy.pop()
        return copy
      })
      void send(last.retryMessage, language)
    },
    [turns, send],
  )

  const reset = useCallback(() => setTurns([]), [])

  const value = useMemo(
    () => ({ turns, pending, send, retry, reset }),
    [turns, pending, send, retry, reset],
  )
  return <ChatContext.Provider value={value}>{children}</ChatContext.Provider>
}

export function useChat() {
  const ctx = useContext(ChatContext)
  if (!ctx) throw new Error("useChat must be used within ChatProvider")
  return ctx
}
