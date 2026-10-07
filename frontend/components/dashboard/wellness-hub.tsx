"use client"

import { useState, useEffect } from "react"
import Link from "next/link"
import {
  Sparkles,
  HeartPulse,
  Droplets,
  Activity,
  ScanSearch,
  ShieldCheck,
  Siren,
  ArrowRight,
  Plus,
  RotateCcw,
  Lightbulb,
  Stethoscope,
  Zap,
  CheckCircle2,
  Moon,
  Wind,
} from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { toast } from "sonner"

export function WellnessHub() {
  const [hydrationGlasses, setHydrationGlasses] = useState(5)
  const maxGlasses = 8

  // Persist hydration state in localStorage for smooth UX
  useEffect(() => {
    try {
      const saved = localStorage.getItem("amrit_wellness_hydration")
      if (saved !== null) {
        setHydrationGlasses(Number(saved))
      }
    } catch {
      // Ignore localStorage access issues
    }
  }, [])

  const handleAddWater = () => {
    if (hydrationGlasses < maxGlasses) {
      const next = hydrationGlasses + 1
      setHydrationGlasses(next)
      try {
        localStorage.setItem("amrit_wellness_hydration", String(next))
      } catch {}
      toast.success("Hydration Logged", {
        description: `Great job! ${next * 250}ml of 2,000ml target achieved today.`,
      })
    } else {
      toast.info("Target Reached! 🎉", {
        description: "You have fulfilled your 2,000ml hydration goal for today.",
      })
    }
  }

  const handleResetWater = () => {
    setHydrationGlasses(0)
    try {
      localStorage.setItem("amrit_wellness_hydration", "0")
    } catch {}
    toast.info("Hydration tracker reset for today.")
  }

  const quickSymptoms = [
    { label: "Headache & Fatigue", query: "I have had a mild headache and tiredness since yesterday" },
    { label: "Cough & Throat Soreness", query: "I have a dry cough and throat irritation" },
    { label: "Seasonal Allergies", query: "What should I do for sneezing and watery eyes during weather change?" },
    { label: "Nutrition & Diet Advice", query: "What are healthy daily meal habits to boost immunity and energy?" },
  ]

  return (
    <div className="flex flex-col gap-6">
      {/* 1. Daily Health Pulse & Preventive Wellness Banner */}
      <div className="relative overflow-hidden rounded-2xl border border-primary/20 bg-gradient-to-br from-primary/10 via-card to-background p-5 sm:p-6 shadow-sm">
        {/* Subtle decorative glow */}
        <div className="pointer-events-none absolute -right-16 -top-16 size-56 rounded-full bg-primary/10 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-16 left-1/3 size-48 rounded-full bg-teal/10 blur-3xl" />

        <div className="relative z-10 flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex-1 space-y-3">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-primary/15 px-3 py-1 text-xs font-semibold text-primary">
                <span className="relative flex size-2">
                  <span className="absolute inline-flex size-full animate-ping rounded-full bg-primary opacity-75"></span>
                  <span className="relative inline-flex size-2 rounded-full bg-primary"></span>
                </span>
                24/7 AI Clinical Assistant Active
              </span>
              <Badge variant="outline" className="border-border text-xs font-medium text-muted-foreground">
                12+ Multilingual Support
              </Badge>
              <Badge variant="secondary" className="text-xs font-medium">
                HIPAA & Data Privacy Guarded
              </Badge>
            </div>

            <div className="space-y-1">
              <h2 className="text-xl font-bold tracking-tight text-foreground sm:text-2xl">
                Daily Wellness Compass & Guidance
              </h2>
              <p className="text-sm text-muted-foreground max-w-2xl leading-relaxed">
                Stay proactive with your health. Monitor daily vitals, seek instant AI symptom triage, and access verified clinical guidance in your native language.
              </p>
            </div>

            {/* Quick symptom check chips */}
            <div className="pt-1">
              <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                Quick Consult Topics:
              </p>
              <div className="mt-2 flex flex-wrap gap-2">
                {quickSymptoms.map((topic, i) => (
                  <Link
                    key={i}
                    href={`/chat?q=${encodeURIComponent(topic.query)}`}
                    className="inline-flex items-center gap-1.5 rounded-full border border-border/80 bg-background/80 px-3 py-1 text-xs font-medium text-foreground transition-all hover:border-primary hover:bg-primary/5 hover:text-primary"
                  >
                    <Sparkles className="size-3 text-primary" />
                    {topic.label}
                  </Link>
                ))}
              </div>
            </div>
          </div>

          {/* Daily Wellness Insight Card */}
          <div className="w-full lg:w-80 shrink-0 rounded-xl border border-primary/15 bg-background/90 p-4 shadow-xs backdrop-blur-sm">
            <div className="flex items-center gap-2 text-primary font-semibold text-xs tracking-wide uppercase">
              <Lightbulb className="size-4" />
              <span>Today&apos;s Clinical Insight</span>
            </div>
            <p className="mt-2 text-xs text-foreground/90 leading-relaxed">
              Taking a brisk 10-minute walk after meals helps stabilize blood glucose and improves digestive vitality by up to 22%.
            </p>
            <div className="mt-3 pt-3 border-t border-border/60 flex items-center justify-between text-xs text-muted-foreground">
              <span>Verified Preventive Protocol</span>
              <Link href="/chat" className="text-primary font-medium hover:underline inline-flex items-center gap-1">
                Learn more <ArrowRight className="size-3" />
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* 2. Interactive Daily Health Metrics & Vitals Snapshot */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {/* Vitality Index */}
        <Card className="overflow-hidden border-border/80 transition-all hover:shadow-sm">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-muted-foreground">Health Vitality Index</span>
              <div className="flex size-8 items-center justify-center rounded-lg bg-primary/10 text-primary">
                <HeartPulse className="size-4" />
              </div>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-2xl font-bold tracking-tight text-foreground">94%</span>
              <Badge variant="secondary" className="bg-primary/15 text-primary text-[10px] font-semibold">
                Optimal
              </Badge>
            </div>
            <p className="mt-1 text-xs text-muted-foreground">Normal sinus rhythm & steady vitals</p>
            <div className="mt-3 h-1.5 w-full overflow-hidden rounded-full bg-muted">
              <div className="h-full rounded-full bg-primary" style={{ width: "94%" }} />
            </div>
          </CardContent>
        </Card>

        {/* Interactive Hydration Tracker */}
        <Card className="overflow-hidden border-border/80 transition-all hover:shadow-sm">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-muted-foreground">Daily Hydration</span>
              <div className="flex size-8 items-center justify-center rounded-lg bg-teal/15 text-teal">
                <Droplets className="size-4" />
              </div>
            </div>
            <div className="mt-2 flex items-center justify-between">
              <div className="flex items-baseline gap-1.5">
                <span className="text-2xl font-bold tracking-tight text-foreground">
                  {hydrationGlasses * 250}
                </span>
                <span className="text-xs text-muted-foreground">/ 2,000 ml</span>
              </div>
              <div className="flex items-center gap-1">
                <Button
                  size="xs"
                  variant="outline"
                  onClick={handleAddWater}
                  className="h-6 px-2 text-xs font-medium gap-1"
                  title="Log 1 glass (+250ml)"
                >
                  <Plus className="size-3" /> Log Glass
                </Button>
                {hydrationGlasses > 0 && (
                  <Button
                    size="icon-xs"
                    variant="ghost"
                    onClick={handleResetWater}
                    className="size-6 text-muted-foreground hover:text-foreground"
                    title="Reset"
                  >
                    <RotateCcw className="size-3" />
                  </Button>
                )}
              </div>
            </div>
            <div className="mt-2 flex items-center gap-1">
              {Array.from({ length: maxGlasses }).map((_, idx) => (
                <div
                  key={idx}
                  className={`h-2 flex-1 rounded-sm transition-all ${
                    idx < hydrationGlasses ? "bg-teal shadow-xs" : "bg-muted"
                  }`}
                  title={`${(idx + 1) * 250} ml`}
                />
              ))}
            </div>
            <p className="mt-2 text-[11px] text-muted-foreground">
              {hydrationGlasses} of {maxGlasses} glasses logged today
            </p>
          </CardContent>
        </Card>

        {/* Activity & Movement */}
        <Card className="overflow-hidden border-border/80 transition-all hover:shadow-sm">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-muted-foreground">Daily Movement</span>
              <div className="flex size-8 items-center justify-center rounded-lg bg-info/10 text-info">
                <Activity className="size-4" />
              </div>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-2xl font-bold tracking-tight text-foreground">6,420</span>
              <span className="text-xs text-muted-foreground">/ 8,000 steps</span>
            </div>
            <p className="mt-1 text-xs text-muted-foreground">80% of daily active mobility goal</p>
            <div className="mt-3 h-1.5 w-full overflow-hidden rounded-full bg-muted">
              <div className="h-full rounded-full bg-info" style={{ width: "80%" }} />
            </div>
          </CardContent>
        </Card>

        {/* Rest & Environmental Quality */}
        <Card className="overflow-hidden border-border/80 transition-all hover:shadow-sm">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-muted-foreground">Rest & Environment</span>
              <div className="flex size-8 items-center justify-center rounded-lg bg-warning/15 text-warning">
                <Moon className="size-4" />
              </div>
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-2xl font-bold tracking-tight text-foreground">7h 45m</span>
              <Badge variant="secondary" className="bg-success/10 text-success text-[10px] font-semibold">
                Good Rest
              </Badge>
            </div>
            <div className="mt-2 flex items-center justify-between text-xs text-muted-foreground">
              <span className="flex items-center gap-1">
                <Wind className="size-3 text-primary" /> AQI: 42 (Healthy)
              </span>
              <span>UV Index: 3 (Moderate)</span>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* 3. Smart Clinical Action Hub (4 Primary Interactive Pathways) */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {/* Pathway 1: AI Symptom Triage */}
        <Link
          href="/chat"
          className="group relative flex flex-col justify-between overflow-hidden rounded-2xl border border-border/80 bg-card p-5 transition-all duration-200 hover:-translate-y-0.5 hover:border-primary/50 hover:shadow-md"
        >
          <div>
            <div className="flex items-center justify-between">
              <div className="flex size-11 items-center justify-center rounded-xl bg-primary/10 text-primary transition-colors group-hover:bg-primary group-hover:text-primary-foreground">
                <Stethoscope className="size-5.5" />
              </div>
              <Badge variant="outline" className="text-[10px] font-semibold text-primary border-primary/20">
                Instant AI
              </Badge>
            </div>
            <h3 className="mt-3 text-base font-bold tracking-tight text-foreground group-hover:text-primary transition-colors">
              AI Symptom Triage
            </h3>
            <p className="mt-1 text-xs text-muted-foreground leading-relaxed">
              Describe symptoms in English, Hindi, or regional languages for immediate triage and guidance.
            </p>
          </div>
          <div className="mt-4 flex items-center text-xs font-semibold text-primary">
            <span>Start Consultation</span>
            <ArrowRight className="ml-1 size-3.5 transition-transform group-hover:translate-x-1" />
          </div>
        </Link>

        {/* Pathway 2: Vision & Prescription Scan */}
        <Link
          href="/vision"
          className="group relative flex flex-col justify-between overflow-hidden rounded-2xl border border-border/80 bg-card p-5 transition-all duration-200 hover:-translate-y-0.5 hover:border-teal/50 hover:shadow-md"
        >
          <div>
            <div className="flex items-center justify-between">
              <div className="flex size-11 items-center justify-center rounded-xl bg-teal/15 text-teal transition-colors group-hover:bg-teal group-hover:text-white">
                <ScanSearch className="size-5.5" />
              </div>
              <Badge variant="outline" className="text-[10px] font-semibold text-teal border-teal/20">
                Gemini Vision
              </Badge>
            </div>
            <h3 className="mt-3 text-base font-bold tracking-tight text-foreground group-hover:text-teal transition-colors">
              Medical Image & Rx
            </h3>
            <p className="mt-1 text-xs text-muted-foreground leading-relaxed">
              Scan prescriptions, skin irritations, test strips, or lab reports for rapid observational analysis.
            </p>
          </div>
          <div className="mt-4 flex items-center text-xs font-semibold text-teal">
            <span>Upload & Scan</span>
            <ArrowRight className="ml-1 size-3.5 transition-transform group-hover:translate-x-1" />
          </div>
        </Link>

        {/* Pathway 3: Vaccine & Preventive Care */}
        <Link
          href="/vaccinations"
          className="group relative flex flex-col justify-between overflow-hidden rounded-2xl border border-border/80 bg-card p-5 transition-all duration-200 hover:-translate-y-0.5 hover:border-info/50 hover:shadow-md"
        >
          <div>
            <div className="flex items-center justify-between">
              <div className="flex size-11 items-center justify-center rounded-xl bg-info/10 text-info transition-colors group-hover:bg-info group-hover:text-info-foreground">
                <ShieldCheck className="size-5.5" />
              </div>
              <Badge variant="outline" className="text-[10px] font-semibold text-info border-info/20">
                WHO Protocol
              </Badge>
            </div>
            <h3 className="mt-3 text-base font-bold tracking-tight text-foreground group-hover:text-info transition-colors">
              Immunization Guide
            </h3>
            <p className="mt-1 text-xs text-muted-foreground leading-relaxed">
              View standardized child and adult immunization timelines with automated due date tracking.
            </p>
          </div>
          <div className="mt-4 flex items-center text-xs font-semibold text-info">
            <span>View Schedule</span>
            <ArrowRight className="ml-1 size-3.5 transition-transform group-hover:translate-x-1" />
          </div>
        </Link>

        {/* Pathway 4: Emergency SOS & Dispatch */}
        <Link
          href="/emergency"
          className="group relative flex flex-col justify-between overflow-hidden rounded-2xl border border-border/80 bg-card p-5 transition-all duration-200 hover:-translate-y-0.5 hover:border-destructive/50 hover:shadow-md"
        >
          <div>
            <div className="flex items-center justify-between">
              <div className="flex size-11 items-center justify-center rounded-xl bg-destructive/10 text-destructive transition-colors group-hover:bg-destructive group-hover:text-destructive-foreground">
                <Siren className="size-5.5" />
              </div>
              <Badge variant="outline" className="text-[10px] font-semibold text-destructive border-destructive/20">
                24/7 Priority
              </Badge>
            </div>
            <h3 className="mt-3 text-base font-bold tracking-tight text-foreground group-hover:text-destructive transition-colors">
              Emergency SOS Care
            </h3>
            <p className="mt-1 text-xs text-muted-foreground leading-relaxed">
              One-tap 108/112 emergency calls, urgent first aid protocols, and live location-based triage.
            </p>
          </div>
          <div className="mt-4 flex items-center text-xs font-semibold text-destructive">
            <span>Emergency Hub</span>
            <ArrowRight className="ml-1 size-3.5 transition-transform group-hover:translate-x-1" />
          </div>
        </Link>
      </div>
    </div>
  )
}
