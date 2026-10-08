"use client"

import { useState, useRef, useEffect, useCallback } from "react"
import {
  Send,
  MessageSquareHeart,
  Bot,
  User,
  AlertCircle,
  RotateCcw,
  Sparkles,
  History,
  Mic,
  MicOff,
  Volume2,
  VolumeX,
  Square,
  Radio,
  Building2,
  Clock,
  Stethoscope,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Spinner } from "@/components/ui/spinner"
import { Textarea } from "@/components/ui/textarea"
import { RiskBadge } from "@/components/shared/risk-badge"
import { EmergencyBanner } from "@/components/shared/emergency-banner"
import { MedicalDisclaimer } from "@/components/shared/medical-disclaimer"
import { useChat, type ChatTurn } from "@/components/providers/chat-provider"
import { useLanguage } from "@/components/providers/language-provider"
import { useChatHistory } from "@/hooks/use-amrit-data"
import { useVoice } from "@/hooks/use-voice"
import { formatDate } from "@/lib/format"
import { cn } from "@/lib/utils"

export default function ChatPage() {
  const { turns, pending, send, reset } = useChat()
  const { language, setLanguage } = useLanguage()
  const { data: history } = useChatHistory()
  const [input, setInput] = useState("")
  const [showHistory, setShowHistory] = useState(false)
  const [autoSpeak, setAutoSpeak] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const lastSpokenIdRef = useRef<string | null>(null)

  const {
    isListening,
    interimTranscript,
    isSpeaking,
    currentlySpeakingId,
    startListening,
    stopListening,
    speak,
    stopSpeaking,
  } = useVoice()

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [turns, pending])

  const handleSpeakTurn = useCallback(
    (turn: ChatTurn) => {
      if (turn.role !== "assistant") return

      let textToSpeak = ""
      if (turn.answer) {
        const concerns = Array.isArray(turn.answer.possible_concerns)
          ? turn.answer.possible_concerns.join(", ")
          : ""
        const selfCare = Array.isArray(turn.answer.self_care)
          ? turn.answer.self_care.join(". ")
          : typeof turn.answer.self_care === "string"
          ? turn.answer.self_care
          : ""

        const parts = [
          turn.answer.summary,
          concerns ? (language === "hi" ? `संभावित समस्याएं: ${concerns}` : `Possible concerns: ${concerns}`) : "",
          selfCare ? (language === "hi" ? `स्व-देखभाल उपाय: ${selfCare}` : `Self-care steps: ${selfCare}`) : "",
          turn.answer.hospital_guidance ? (language === "hi" ? `अस्पताल निर्देश: ${turn.answer.hospital_guidance}` : `Hospital guidance: ${turn.answer.hospital_guidance}`) : "",
          turn.answer.recovery_timeline ? (language === "hi" ? `ठीक होने का समय: ${turn.answer.recovery_timeline}` : `Recovery timeline: ${turn.answer.recovery_timeline}`) : "",
          (turn.answer.specialist_consultation || turn.answer.when_to_seek_care)
            ? (language === "hi" ? `विशेषज्ञ परामर्श: ${turn.answer.specialist_consultation || turn.answer.when_to_seek_care}` : `Specialist consultation: ${turn.answer.specialist_consultation || turn.answer.when_to_seek_care}`)
            : "",
          turn.answer.next_step || turn.answer.recommended_next_step || "",
        ].filter(Boolean)

        textToSpeak = parts.join(". ")
      } else if (turn.text) {
        textToSpeak = turn.text
      }

      if (textToSpeak) {
        speak(textToSpeak, language, turn.id)
      }
    },
    [language, speak]
  )

  // Auto-speak new assistant responses when hands-free voice assistant mode is active
  useEffect(() => {
    if (!autoSpeak) return
    const latestTurn = turns[turns.length - 1]
    if (
      latestTurn &&
      latestTurn.role === "assistant" &&
      latestTurn.id !== lastSpokenIdRef.current
    ) {
      lastSpokenIdRef.current = latestTurn.id
      handleSpeakTurn(latestTurn)
    }
  }, [turns, autoSpeak, handleSpeakTurn])

  async function handleSend(e?: React.FormEvent) {
    if (e) e.preventDefault()
    if (!input.trim() || pending) return
    const msg = input.trim()
    setInput("")
    if (isListening) stopListening()
    await send(msg, language)
  }

  const handleMicToggle = () => {
    if (isListening) {
      stopListening()
    } else {
      startListening(language, (finalText) => {
        setInput((prev) => (prev ? `${prev.trim()} ${finalText}` : finalText))
      })
    }
  }

  return (
    <div className="flex h-[calc(100vh-8.5rem)] flex-col gap-4">
      {/* Header with language selector, voice controls, and history */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b pb-3">
        <div className="flex items-center gap-2.5">
          <div className="flex size-9 items-center justify-center rounded-xl bg-primary/10 text-primary">
            <MessageSquareHeart className="size-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold tracking-tight">AI Health Consultation</h1>
              <span className="inline-flex items-center gap-1 rounded-full bg-primary/10 px-2 py-0.5 text-[10px] font-semibold text-primary">
                <Radio className="size-2.5 animate-pulse" /> Voice Enabled
              </span>
            </div>
            <p className="text-xs text-muted-foreground">
              Multilingual symptom triage & voice consultation in Hindi and English
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* Language toggle: English & Hindi */}
          <div className="flex items-center rounded-lg border border-border bg-card p-1 text-xs">
            <button
              type="button"
              onClick={() => {
                setLanguage("en")
                if (isListening) stopListening()
                if (isSpeaking) stopSpeaking()
              }}
              className={cn(
                "rounded px-2.5 py-1 font-medium transition-colors",
                language === "en" ? "bg-primary text-primary-foreground shadow-sm" : "text-muted-foreground hover:text-foreground"
              )}
              title="Switch to English voice & text"
            >
              English
            </button>
            <button
              type="button"
              onClick={() => {
                setLanguage("hi")
                if (isListening) stopListening()
                if (isSpeaking) stopSpeaking()
              }}
              className={cn(
                "rounded px-2.5 py-1 font-medium transition-colors",
                language === "hi" ? "bg-primary text-primary-foreground shadow-sm" : "text-muted-foreground hover:text-foreground"
              )}
              title="हिंदी आवाज़ और टेक्स्ट में बदलें"
            >
              हिंदी (Hindi)
            </button>
          </div>

          {/* Auto Read Aloud (Voice Assistant) Toggle */}
          <Button
            type="button"
            variant={autoSpeak ? "default" : "outline"}
            size="sm"
            onClick={() => {
              if (autoSpeak) stopSpeaking()
              setAutoSpeak(!autoSpeak)
            }}
            className="gap-1.5 text-xs h-8"
            title="Automatically read aloud new assistant replies in chosen language"
          >
            {autoSpeak ? (
              <Volume2 className="size-3.5 animate-pulse text-primary-foreground" />
            ) : (
              <VolumeX className="size-3.5 text-muted-foreground" />
            )}
            <span className="hidden sm:inline">Voice Assistant</span>
            <span className="text-[10px] font-bold uppercase opacity-85">{autoSpeak ? "ON" : "OFF"}</span>
          </Button>

          <Button
            variant="outline"
            size="sm"
            onClick={() => setShowHistory(!showHistory)}
            className="gap-1.5 h-8"
          >
            <History className="size-4" />
            <span className="hidden sm:inline">History</span>
          </Button>

          {turns.length > 0 && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => {
                if (isSpeaking) stopSpeaking()
                if (isListening) stopListening()
                reset()
              }}
              title="Start new session"
              className="h-8 px-2"
            >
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
                  Describe symptoms or click the microphone to speak in {language === "hi" ? "हिंदी" : "English"}.
                  AMRIT checks for medical emergencies automatically.
                </p>
                <div className="mt-6 flex flex-wrap justify-center gap-2">
                  {[
                    "I have a fever, sore throat, and cough",
                    "What should I do for a mild sprain?",
                    "मुझे 2 दिन से सिरदर्द और चक्कर आ रहे हैं",
                    "गले में खराश और सूखी खांसी के घरेलू उपाय",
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
                  const isCurrentSpeaking = isSpeaking && currentlySpeakingId === turn.id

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
                              <div className="flex items-center gap-2">
                                <span className="text-xs font-semibold text-primary">AMRIT AI Response</span>
                                {/* Voice Audio Listen Button */}
                                <button
                                  type="button"
                                  onClick={() => handleSpeakTurn(turn)}
                                  className={cn(
                                    "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-medium transition-colors cursor-pointer",
                                    isCurrentSpeaking
                                      ? "bg-destructive/15 text-destructive animate-pulse"
                                      : "bg-muted text-muted-foreground hover:bg-primary/10 hover:text-primary"
                                  )}
                                  title={
                                    isCurrentSpeaking
                                      ? "Stop playback"
                                      : language === "hi"
                                      ? "आवाज़ में सुनें (हिंदी)"
                                      : "Read aloud in English"
                                  }
                                >
                                  {isCurrentSpeaking ? (
                                    <>
                                      <VolumeX className="size-3" />
                                      <span>Stop Audio</span>
                                    </>
                                  ) : (
                                    <>
                                      <Volume2 className="size-3" />
                                      <span>Listen ({language === "hi" ? "हिंदी" : "EN"})</span>
                                    </>
                                  )}
                                </button>
                              </div>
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
                                      {language === "hi" ? "संभावित समस्याएं (Possible Concerns)" : "Possible Concerns"}
                                    </h4>
                                    <ul className="mt-1 list-disc list-inside space-y-0.5 text-xs text-foreground/90">
                                      {turn.answer.possible_concerns.map((concern, idx) => (
                                        <li key={idx}>{concern}</li>
                                      ))}
                                    </ul>
                                  </div>
                                )}

                                {/* Self-Care Guidance - strictly rendered in bullet points */}
                                {(() => {
                                  const selfCareItems: string[] = Array.isArray(turn.answer.self_care)
                                    ? turn.answer.self_care
                                    : typeof turn.answer.self_care === "string"
                                    ? turn.answer.self_care
                                        .split(/(?:\r?\n|[•●▪-]\s*|\d+\.\s+)/)
                                        .map((s) => s.trim())
                                        .filter((s) => s.length > 0)
                                    : []

                                  if (selfCareItems.length === 0) return null

                                  return (
                                    <div className="rounded-xl border border-primary/20 bg-primary/5 p-3 text-xs">
                                      <h4 className="flex items-center gap-1.5 font-bold uppercase tracking-wider text-primary">
                                        <Sparkles className="size-3.5" />
                                        {language === "hi"
                                          ? "स्व-देखभाल उपाय (Self-Care Guidance):"
                                          : "Self-Care Guidance (Key Actions):"}
                                      </h4>
                                      <ul className="mt-2 list-disc list-inside space-y-1.5 text-foreground/90 leading-relaxed">
                                        {selfCareItems.map((item, idx) => (
                                          <li key={idx} className="pl-0.5">
                                            {item}
                                          </li>
                                        ))}
                                      </ul>
                                    </div>
                                  )
                                })()}

                                {/* Hospital Consultation Guidance */}
                                {turn.answer.hospital_guidance && (
                                  <div className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-xs text-red-700 dark:text-red-400">
                                    <div className="flex items-center gap-1.5 font-bold mb-1">
                                      <Building2 className="size-3.5 shrink-0 text-red-600 dark:text-red-400" />
                                      <span>
                                        {language === "hi"
                                          ? "अस्पताल परामर्श निर्देश (Hospital Consultation Guidance):"
                                          : "When to Consult Hospital / Emergency Care:"}
                                      </span>
                                    </div>
                                    <p className="text-foreground/90 leading-relaxed pl-5">
                                      {turn.answer.hospital_guidance}
                                    </p>
                                  </div>
                                )}

                                {/* Recovery Time Period & Specialist Consultation */}
                                {(turn.answer.recovery_timeline || turn.answer.specialist_consultation || turn.answer.when_to_seek_care) && (
                                  <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-3 text-xs space-y-2">
                                    {turn.answer.recovery_timeline && (
                                      <div className="flex items-start gap-2">
                                        <Clock className="size-3.5 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
                                        <div>
                                          <span className="font-semibold text-amber-900 dark:text-amber-300">
                                            {language === "hi"
                                              ? "अपेक्षित ठीक होने की समयावधि (Recovery Timeframe):"
                                              : "Expected Recovery Time Period:"}
                                          </span>{" "}
                                          <span className="text-foreground/90">{turn.answer.recovery_timeline}</span>
                                        </div>
                                      </div>
                                    )}
                                    {(turn.answer.specialist_consultation || turn.answer.when_to_seek_care) && (
                                      <div className="flex items-start gap-2">
                                        <Stethoscope className="size-3.5 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
                                        <div>
                                          <span className="font-semibold text-amber-900 dark:text-amber-300">
                                            {language === "hi"
                                              ? "यदि इस समयावधि में ठीक न हों तो विशेषज्ञ डॉक्टर से परामर्श लें:"
                                              : "Consult Specialist if not cured within this time period:"}
                                          </span>{" "}
                                          <span className="text-foreground/90 leading-relaxed">
                                            {turn.answer.specialist_consultation || turn.answer.when_to_seek_care}
                                          </span>
                                        </div>
                                      </div>
                                    )}
                                  </div>
                                )}

                                {turn.answer.warning_signs && turn.answer.warning_signs.length > 0 && (
                                  <div className="rounded-lg bg-destructive/10 p-2.5 text-destructive text-xs">
                                    <span className="font-bold">
                                      {language === "hi" ? "चेतावनी के संकेत (Warning Signs):" : "Warning Signs:"}
                                    </span>
                                    <ul className="mt-1 list-disc list-inside">
                                      {turn.answer.warning_signs.map((sign, idx) => (
                                        <li key={idx}>{sign}</li>
                                      ))}
                                    </ul>
                                  </div>
                                )}

                                {(turn.answer.next_step || turn.answer.recommended_next_step) && (
                                  <div className="rounded-lg bg-accent p-2.5 text-accent-foreground text-xs">
                                    <span className="font-semibold">
                                      {language === "hi" ? "सलाह / अगला कदम:" : "Recommended Next Step:"}
                                    </span>{" "}
                                    {turn.answer.next_step || turn.answer.recommended_next_step}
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
                <span>
                  {language === "hi" ? "AMRIT लक्षणों का विश्लेषण कर रहा है..." : "AMRIT is analyzing symptoms..."}
                </span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Box with Voice Chat Controls */}
          <form onSubmit={handleSend} className="border-t border-border p-3 sm:p-4 bg-card">
            {/* Live Voice Recording Status Banner */}
            {isListening && (
              <div className="mb-2.5 flex items-center justify-between rounded-xl border border-primary/40 bg-primary/10 px-3.5 py-2 text-xs text-primary animate-pulse">
                <div className="flex items-center gap-2 min-w-0">
                  <span className="relative flex size-2.5 shrink-0">
                    <span className="absolute inline-flex size-full animate-ping rounded-full bg-primary opacity-75"></span>
                    <span className="relative inline-flex size-2.5 rounded-full bg-primary"></span>
                  </span>
                  <span className="font-semibold shrink-0">
                    {language === "hi" ? "बोलिए, हिंदी में सुन रहे हैं..." : "Listening in English..."}
                  </span>
                  {interimTranscript && (
                    <span className="truncate italic text-foreground font-normal">
                      &ldquo;{interimTranscript}&rdquo;
                    </span>
                  )}
                </div>
                <button
                  type="button"
                  onClick={stopListening}
                  className="rounded-md bg-primary px-2.5 py-1 text-[11px] font-semibold text-primary-foreground hover:bg-primary/90 transition-colors shrink-0 ml-2"
                >
                  Done
                </button>
              </div>
            )}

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
                  isListening
                    ? language === "hi"
                      ? "सुन रहे हैं... बोलिए..."
                      : "Listening... speak now..."
                    : language === "hi"
                    ? "अपने लक्षणों का वर्णन करें या माइक पर क्लिक करके हिंदी में बोलें..."
                    : "Describe symptoms or tap mic to speak in English..."
                }
                className="min-h-[48px] max-h-32 resize-none text-sm"
                rows={1}
                disabled={pending}
              />

              {/* Voice Chat Microphone Button */}
              <Button
                type="button"
                variant={isListening ? "destructive" : "outline"}
                size="lg"
                onClick={handleMicToggle}
                disabled={pending}
                className={cn(
                  "h-12 w-12 shrink-0 rounded-lg transition-all",
                  isListening
                    ? "animate-pulse border-destructive bg-destructive text-destructive-foreground shadow-md"
                    : "border-primary/30 text-primary hover:border-primary hover:bg-primary/10"
                )}
                title={
                  isListening
                    ? "Stop voice input"
                    : language === "hi"
                    ? "हिंदी में बोलें (Click to speak in Hindi)"
                    : "Speak in English (Click to speak in English)"
                }
              >
                {isListening ? <Square className="size-4 fill-current" /> : <Mic className="size-5" />}
                <span className="sr-only">
                  {isListening ? "Stop listening" : language === "hi" ? "हिंदी आवाज़" : "Voice input"}
                </span>
              </Button>

              <Button type="submit" size="lg" disabled={!input.trim() || pending} className="h-12 px-5">
                {pending ? <Spinner /> : <Send className="size-4" />}
                <span className="sr-only">Send</span>
              </Button>
            </div>

            <div className="mt-2.5 flex flex-wrap items-center justify-between gap-2 text-[11px] text-muted-foreground px-1">
              <div className="flex items-center gap-1.5">
                <span className="inline-flex items-center gap-1 font-medium text-foreground">
                  <Mic className="size-3 text-primary" />
                  Voice Mode:
                </span>
                <span className="rounded bg-muted px-1.5 py-0.5 font-semibold text-primary">
                  {language === "hi" ? "हिंदी (Hindi - hi-IN)" : "English (en-IN)"}
                </span>
                <span className="text-muted-foreground">· Tap mic to talk</span>
              </div>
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
