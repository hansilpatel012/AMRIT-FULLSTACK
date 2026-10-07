"use client"

import { useState, useEffect, useRef, useCallback } from "react"
import { toast } from "sonner"

// Type definitions for Web Speech API
interface SpeechRecognitionEventLike extends Event {
  resultIndex: number
  results: {
    length: number
    item(index: number): {
      length: number
      item(index: number): { transcript: string; confidence: number }
      isFinal: boolean
      [index: number]: { transcript: string; confidence: number }
    }
    [index: number]: {
      length: number
      isFinal: boolean
      [index: number]: { transcript: string; confidence: number }
    }
  }
}

interface SpeechRecognitionErrorEventLike extends Event {
  error: string
  message?: string
}

interface SpeechRecognitionInstance extends EventTarget {
  continuous: boolean
  interimResults: boolean
  lang: string
  start(): void
  stop(): void
  abort(): void
  onresult: ((event: SpeechRecognitionEventLike) => void) | null
  onerror: ((event: SpeechRecognitionErrorEventLike) => void) | null
  onend: (() => void) | null
  onstart: (() => void) | null
}

interface SpeechRecognitionConstructor {
  new (): SpeechRecognitionInstance
}

declare global {
  interface Window {
    SpeechRecognition?: SpeechRecognitionConstructor
    webkitSpeechRecognition?: SpeechRecognitionConstructor
  }
}

export function useVoice() {
  const [isListening, setIsListening] = useState(false)
  const [interimTranscript, setInterimTranscript] = useState("")
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [currentlySpeakingId, setCurrentlySpeakingId] = useState<string | null>(null)
  const [hasRecognitionSupport, setHasRecognitionSupport] = useState(false)
  const [hasSynthesisSupport, setHasSynthesisSupport] = useState(false)

  const recognitionRef = useRef<SpeechRecognitionInstance | null>(null)
  const currentLangRef = useRef<"en" | "hi">("en")

  useEffect(() => {
    if (typeof window !== "undefined") {
      const recognitionSupported = Boolean(
        window.SpeechRecognition || window.webkitSpeechRecognition
      )
      const synthesisSupported = typeof window.speechSynthesis !== "undefined"
      setHasRecognitionSupport(recognitionSupported)
      setHasSynthesisSupport(synthesisSupported)
    }

    return () => {
      // Cleanup any active speech or recognition on unmount
      if (recognitionRef.current) {
        try {
          recognitionRef.current.abort()
        } catch {}
      }
      if (typeof window !== "undefined" && window.speechSynthesis) {
        try {
          window.speechSynthesis.cancel()
        } catch {}
      }
    }
  }, [])

  /**
   * Start speech-to-text recognition in English or Hindi
   */
  const startListening = useCallback(
    (
      lang: "en" | "hi",
      onFinalResult?: (transcript: string) => void
    ) => {
      if (typeof window === "undefined") return

      const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition
      if (!SpeechRec) {
        toast.error("Voice input not supported", {
          description: "Your browser does not support Speech Recognition. Please try Google Chrome or Microsoft Edge.",
        })
        return
      }

      // Stop previous instance if running
      if (recognitionRef.current) {
        try {
          recognitionRef.current.abort()
        } catch {}
      }

      try {
        const recognition = new SpeechRec()
        recognitionRef.current = recognition
        currentLangRef.current = lang

        // Set locale: hi-IN for Hindi, en-IN / en-US for English
        recognition.lang = lang === "hi" ? "hi-IN" : "en-IN"
        recognition.continuous = false
        recognition.interimResults = true

        recognition.onstart = () => {
          setIsListening(true)
          setInterimTranscript("")
          toast.info(lang === "hi" ? "हिंदी में बोलिए... (Listening)" : "Listening in English...", {
            id: "voice-listening-toast",
            duration: 3000,
          })
        }

        recognition.onresult = (event: SpeechRecognitionEventLike) => {
          let currentInterim = ""
          let finalTranscript = ""

          for (let i = event.resultIndex; i < event.results.length; i++) {
            const resultItem = event.results[i]
            const text = resultItem[0]?.transcript || ""
            if (resultItem.isFinal) {
              finalTranscript += text
            } else {
              currentInterim += text
            }
          }

          if (currentInterim) {
            setInterimTranscript(currentInterim)
          }

          if (finalTranscript) {
            setInterimTranscript(finalTranscript)
            if (onFinalResult) {
              onFinalResult(finalTranscript)
            }
          }
        }

        recognition.onerror = (event: SpeechRecognitionErrorEventLike) => {
          setIsListening(false)
          setInterimTranscript("")

          if (event.error === "not-allowed") {
            toast.error("Microphone Access Blocked", {
              description: "Please allow microphone permissions in your browser address bar to use Voice Chat.",
            })
          } else if (event.error === "no-speech") {
            toast.warning("No speech detected", {
              description: "Please try speaking closer to your microphone.",
            })
          } else if (event.error !== "aborted") {
            toast.error("Speech Recognition Error", {
              description: event.error || "Could not process audio.",
            })
          }
        }

        recognition.onend = () => {
          setIsListening(false)
          recognitionRef.current = null
        }

        recognition.start()
      } catch (err) {
        setIsListening(false)
        console.error("Speech recognition start failed:", err)
      }
    },
    []
  )

  /**
   * Stop speech-to-text recognition
   */
  const stopListening = useCallback(() => {
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop()
      } catch {}
      recognitionRef.current = null
    }
    setIsListening(false)
  }, [])

  /**
   * Text-to-speech audio playback in English or Hindi
   */
  const speak = useCallback(
    (text: string, lang: "en" | "hi", id?: string) => {
      if (typeof window === "undefined" || !window.speechSynthesis) {
        toast.error("Speech playback is not supported by your browser.")
        return
      }

      // If already speaking the same message, toggle/stop it
      if (isSpeaking && currentlySpeakingId === id) {
        stopSpeaking()
        return
      }

      try {
        window.speechSynthesis.cancel()

        const cleanText = text
          .replace(/[#*_~`]/g, "") // Strip markdown symbols
          .replace(/https?:\/\/\S+/g, "") // Strip raw links
          .trim()

        if (!cleanText) return

        const utterance = new SpeechSynthesisUtterance(cleanText)
        utterance.lang = lang === "hi" ? "hi-IN" : "en-IN"
        utterance.rate = lang === "hi" ? 0.9 : 0.95
        utterance.pitch = 1.0

        // Attempt to find a native voice matching the language
        const voices = window.speechSynthesis.getVoices()
        if (voices && voices.length > 0) {
          const targetLangPrefix = lang === "hi" ? "hi" : "en"
          const matchedVoice = voices.find((v) =>
            v.lang.toLowerCase().startsWith(targetLangPrefix)
          )
          if (matchedVoice) {
            utterance.voice = matchedVoice
          }
        }

        utterance.onstart = () => {
          setIsSpeaking(true)
          setCurrentlySpeakingId(id ?? "current")
        }

        utterance.onend = () => {
          setIsSpeaking(false)
          setCurrentlySpeakingId(null)
        }

        utterance.onerror = () => {
          setIsSpeaking(false)
          setCurrentlySpeakingId(null)
        }

        window.speechSynthesis.speak(utterance)
      } catch (err) {
        console.error("Speech synthesis failed:", err)
        setIsSpeaking(false)
        setCurrentlySpeakingId(null)
      }
    },
    [isSpeaking, currentlySpeakingId]
  )

  /**
   * Stop text-to-speech audio playback
   */
  const stopSpeaking = useCallback(() => {
    if (typeof window !== "undefined" && window.speechSynthesis) {
      try {
        window.speechSynthesis.cancel()
      } catch {}
    }
    setIsSpeaking(false)
    setCurrentlySpeakingId(null)
  }, [])

  return {
    isListening,
    interimTranscript,
    isSpeaking,
    currentlySpeakingId,
    hasRecognitionSupport,
    hasSynthesisSupport,
    startListening,
    stopListening,
    speak,
    stopSpeaking,
  }
}
