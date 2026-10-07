"use client"

import { useState, useRef, useEffect } from "react"
import {
  Send,
  MessageSquareHeart,
  Bot,
  User,
  AlertCircle,
  RotateCcw,
  Sparkles,
  History,
  ShieldAlert,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Spinner } from "@/components/ui/spinner"
import { Textarea } from "@/components/ui/textarea"
import { RiskBadge } from "@/components/shared/risk-badge"
import { EmergencyBanner } from "@/components/shared/emergency-banner"
import { MedicalDisclaimer } from "@/components/shared/medical-disclaimer"
import { useChat } from "@/components/providers/chat-provider"
import { useLanguage } from "@/components/providers/language-provider"
import { useChatHistory } from "@/hooks/use-amrit-data"
import { formatDate } from "@/lib/format"
import { cn } from "@/lib/utils"

export default function ChatPage() {
  const { turns, pending, send, reset } = useChat()
  const { language, setLanguage } = useLanguage()
  const { data: history } = useChatHistory()
  const [input, setInput] = useState("")
  const [showHistory, setShowHistory] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [turns, pending])

  async function handleSend(e?: React.FormEvent) {
    if (e) e.preventDefault()
    if (!input.trim() || pending) return
    const msg = input.trim()
    setInput("")
    await send(msg, language)
  }

  return (
    <div className="flex h-[calc(100vh-8.5rem)] flex-col gap-4">
      {/* Header with language selector and history toggle */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b pb-3">
        <div className="flex items-center gap-2.5">
          <div className="flex size-9 items-center justify-center rounded-xl bg-primary/10 text-primary">
            <MessageSquareHeart className="size-5" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight">AI Health Consultation</h1>
            <p className="text-xs text-muted-foreground">
              Multilingual symptom triage & clinical guidance
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {/* Language toggle */}
          <div className="flex items-center rounded-lg border border-border bg-card p-1 text-xs">
            <button
              type="button"
              onClick={() => setLanguage("en")}
              className={cn(
                "rounded px-2.5 py-1 font-medium transition-colors",
                language === "en" ? "bg-primary text-primary-foreground shadow-sm" : "text-muted-foreground"
              )}
            >
              English
            </button>
            <button
              type="button"
              onClick={() => setLanguage("hi")}
              className={cn(
                "rounded px-2.5 py-1 font-medium transition-colors",
                language === "hi" ? "bg-primary text-primary-foreground shadow-sm" : "text-muted-foreground"
              )}
            >
              हिंदी (Hindi)
            </button>
          </div>

          <Button
            variant="outline"
            size="sm"
            onClick={() => setShowHistory(!showHistory)}
            className="gap-1.5"
          >
            <History className="size-4" />
            <span className="hidden sm:inline">History</span>
          </Button>

          {turns.length > 0 && (
            <Button variant="ghost" size="sm" onClick={reset} title="Start new session">
              <RotateCcw className="size-4" />
            </Button>
          )}
        </div>
      </div>

      {/* Main chat layout */}
      <div className="flex flex-1 gap-4 overflow-hidden">
        {/* Chat message thread */}
        <div className="flex flex-1 flex-col overflow-hidden rounded-2xl border border-border bg-card shadow-sm">
          <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4">
            {turns.length === 0 ? (
              <div className="flex h-full flex-col items-center justify-center text-center px-4">
                <div className="flex size-14 items-center justify-center rounded-2xl bg-primary/10 text-primary">
                  <Sparkles className="size-7" />
                </div>
                <h3 className="mt-4 text-lg font-bold">How can AMRIT assist you today?</h3>
                <p className="mt-1.5 max-w-md text-sm text-muted-foreground">
                  Describe your symptoms, ask about medications, or explore preventative wellness.
                  AMRIT checks for medical emergencies automatically.
                </p>
                <div className="mt-6 flex flex-wrap justify-center gap-2">
                  {[
                    "I have a fever, sore throat, and cough",
                    "What should I do for a mild sprain?",
                    "मुझे 2 दिन से सिरदर्द और चक्कर आ रहे हैं",
                    "When is the next tetanus booster due?",
                  ].map((preset) => (
                    <button
                      key={preset}
                      type="button"
                      onClick={() => {
                        setInput(preset)
                      }}
                      className="rounded-full border border-border bg-background px-3.5 py-1.5 text-xs font-medium text-foreground transition-colors hover:border-primary/50 hover:bg-muted"
                    >
                      {preset}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              turns.map((turn) => {
                if (turn.role === "user") {
                  return (
                    <div key={turn.id} className="flex justify-end">
                      <div className="flex max-w-xl items-start gap-2.5">
                        <div className="rounded-2xl rounded-tr-none bg-primary px-4 py-3 text-sm text-primary-foreground shadow-sm">
                          {turn.content}
                        </div>
                        <div className="flex size-8 shrink-0 items-center justify-center rounded-full bg-primary/15 text-primary">
                          <User className="size-4" />
                        </div>
                      </div>
                    </div>
                  )
                }

                if (turn.role === "assistant") {
                  return (
                    <div key={turn.id} className="flex justify-start">
                      <div className="flex max-w-2xl items-start gap-2.5">
                        <div className="flex size-8 shrink-0 items-center justify-center rounded-full bg-teal/15 text-teal">
                          <Bot className="size-4" />
                        </div>
                        <div className="flex flex-col gap-2 w-full">
                          {turn.isEmergency && (
                            <EmergencyBanner compact className="mb-1" />
                          )}

                          <div className="rounded-2xl rounded-tl-none border border-border bg-background p-4 text-sm shadow-sm">
                            <div className="flex items-center justify-between gap-2 border-b border-border pb-2 mb-3">
                              <span className="text-xs font-semibold text-primary">AMRIT AI Response</span>
                              <RiskBadge level={turn.riskLevel} />
                            </div>

                            {turn.answer ? (
                              <div className="space-y-3">
                                {turn.answer.summary && (
                                  <p className="font-medium text-foreground">{turn.answer.summary}</p>
                                )}

                                {turn.answer.possible_concerns && turn.answer.possible_concerns.length > 0 && (
                                  <div>
                                    <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground">
                                      Possible Concerns
                                    </h4>
                                    <ul className="mt-1 list-disc list-inside space-y-0.5 text-xs text-foreground/90">
                                      {turn.answer.possible_concerns.map((concern, idx) => (
                                        <li key={idx}>{concern}</li>
                                      ))}
                                    </ul>
                                  </div>
                                )}

                                {turn.answer.self_care && (
                                  <div>
                                    <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground">
                                      Self-Care Guidance
                                    </h4>
                                    <p className="mt-1 text-xs text-foreground/90">{turn.answer.self_care}</p>
                                  </div>
                                )}

                                {turn.answer.warning_signs && turn.answer.warning_signs.length > 0 && (
                                  <div className="rounded-lg bg-destructive/10 p-2.5 text-destructive text-xs">
                                    <span className="font-bold">Warning Signs:</span>
                                    <ul className="mt-1 list-disc list-inside">
                                      {turn.answer.warning_signs.map((sign, idx) => (
                                        <li key={idx}>{sign}</li>
                                      ))}
                                    </ul>
                                  </div>
                                )}

                                {turn.answer.next_step && (
                                  <div className="rounded-lg bg-accent p-2.5 text-accent-foreground text-xs">
                                    <span className="font-semibold">Recommended Next Step:</span>{" "}
                                    {turn.answer.next_step}
                                  </div>
                                )}
                              </div>
                            ) : (
                              <p className="text-foreground/90 whitespace-pre-wrap">{turn.text}</p>
                            )}
                          </div>
                        </div>
                      </div>
                    </div>
                  )
                }

                if (turn.role === "error") {
                  return (
                    <div key={turn.id} className="flex justify-start">
                      <div className="flex max-w-md items-center gap-2 rounded-xl border border-destructive/30 bg-destructive/10 p-3 text-xs text-destructive">
                        <AlertCircle className="size-4 shrink-0" />
                        <span>{turn.content}</span>
                      </div>
                    </div>
                  )
                }

                return null
              })
            )}

            {pending && (
              <div className="flex items-center gap-2 text-xs text-muted-foreground">
                <Spinner className="size-4 text-primary" />
                <span>AMRIT is analyzing symptoms...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Box */}
          <form onSubmit={handleSend} className="border-t border-border p-3 sm:p-4 bg-card">
            <div className="flex items-end gap-2">
              <Textarea
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault()
                    handleSend()
                  }
                }}
                placeholder={
                  language === "hi"
                    ? "अपने लक्षणों का वर्णन करें (उदा. मुझे 2 दिन से बुखार है)..."
                    : "Describe symptoms or health questions (e.g. fever, headaches)..."
                }
                className="min-h-[48px] max-h-32 resize-none text-sm"
                rows={1}
                disabled={pending}
              />
              <Button type="submit" size="lg" disabled={!input.trim() || pending} className="h-12 px-5">
                {pending ? <Spinner /> : <Send className="size-4" />}
                <span className="sr-only">Send</span>
              </Button>
            </div>
            <div className="mt-2 text-center">
              <MedicalDisclaimer />
            </div>
          </form>
        </div>

        {/* History drawer/sidebar */}
        {showHistory && (
          <div className="w-80 shrink-0 flex flex-col rounded-2xl border border-border bg-card p-4 shadow-sm overflow-hidden animate-rise">
            <div className="flex items-center justify-between border-b pb-2 mb-3">
              <h3 className="text-sm font-bold">Past Consultations</h3>
              <Button variant="ghost" size="sm" onClick={() => setShowHistory(false)}>
                ✕
              </Button>
            </div>
            <div className="flex-1 overflow-y-auto space-y-2 pr-1">
              {history && history.length > 0 ? (
                history.map((item) => (
                  <div
                    key={item.id}
                    onClick={() => {
                      setInput(item.message)
                      setShowHistory(false)
                    }}
                    className="cursor-pointer rounded-xl border border-border p-2.5 text-xs transition-colors hover:bg-muted"
                  >
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-semibold text-muted-foreground">
                        {item.createdAt ? formatDate(item.createdAt) : "Past"}
                      </span>
                      <RiskBadge level={item.riskLevel} />
                    </div>
                    <p className="line-clamp-2 text-foreground font-medium">{item.message}</p>
                  </div>
                ))
              ) : (
                <p className="text-center text-xs text-muted-foreground py-8">No past chats found</p>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
