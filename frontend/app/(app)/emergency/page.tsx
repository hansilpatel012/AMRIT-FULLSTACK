"use client"

import { useState } from "react"
import {
  Siren,
  Phone,
  AlertTriangle,
  HeartPulse,
  Clock,
  ShieldAlert,
  CheckCircle2,
  AlertCircle,
  Activity,
  Send,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Textarea } from "@/components/ui/textarea"
import { Spinner } from "@/components/ui/spinner"
import { sendEmergencyRequest, getErrorMessage, type EmergencyResponse } from "@/lib/api"

export default function EmergencyPage() {
  const [description, setDescription] = useState("")
  const [submitting, setSubmitting] = useState(false)
  const [response, setResponse] = useState<EmergencyResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  async function handleTriggerEmergency(msg?: string) {
    const text = msg || description.trim() || "Emergency medical event triggered"
    setSubmitting(true)
    setError(null)

    try {
      const res = await sendEmergencyRequest(text)
      setResponse(res)
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="flex flex-col gap-6 pb-12">
      {/* Urgent Warning Header */}
      <div className="rounded-2xl bg-destructive p-6 text-primary-foreground shadow-md">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-4">
            <div className="flex size-12 shrink-0 items-center justify-center rounded-2xl bg-primary-foreground/15">
              <Siren className="size-7 animate-pulse text-primary-foreground" />
            </div>
            <div>
              <h1 className="text-2xl font-black tracking-tight">EMERGENCY ASSISTANCE</h1>
              <p className="mt-1 text-sm text-primary-foreground/90 max-w-xl">
                If you or someone around you is facing a life-threatening crisis, call emergency services immediately.
                Do not wait for online analysis.
              </p>
            </div>
          </div>

          <div className="flex shrink-0 flex-wrap gap-2.5">
            <Button
              size="lg"
              nativeButton={false}
              render={<a href="tel:112" />}
              className="bg-primary-foreground font-bold text-destructive hover:bg-primary-foreground/90 h-12 px-6"
            >
              <Phone data-icon="inline-start" />
              Call 112 (National)
            </Button>
            <Button
              size="lg"
              nativeButton={false}
              render={<a href="tel:108" />}
              className="bg-primary-foreground/20 font-bold text-primary-foreground hover:bg-primary-foreground/30 h-12 px-6"
            >
              <HeartPulse data-icon="inline-start" />
              Call 108 (Ambulance)
            </Button>
          </div>
        </div>
      </div>

      {/* Emergency Contacts Directory */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[
          { name: "National Emergency", number: "112", desc: "All-in-one police, fire & medical", color: "text-destructive" },
          { name: "Medical Ambulance", number: "108", desc: "Emergency medical response team", color: "text-primary" },
          { name: "Pregnancy & Infant Help", number: "102", desc: "Maternal & pediatric transport", color: "text-teal" },
          { name: "Women Helpline", number: "1091", desc: "24x7 crisis & safety assistance", color: "text-info" },
        ].map((contact) => (
          <Card key={contact.number} className="p-4 transition-all hover:border-primary/50">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs font-semibold text-muted-foreground uppercase">{contact.name}</p>
                <a
                  href={`tel:${contact.number}`}
                  className={`mt-1 block text-2xl font-black ${contact.color} hover:underline`}
                >
                  {contact.number}
                </a>
                <p className="mt-1 text-xs text-muted-foreground">{contact.desc}</p>
              </div>
              <Button
                variant="outline"
                size="icon-sm"
                nativeButton={false}
                render={<a href={`tel:${contact.number}`} />}
                aria-label={`Call ${contact.number}`}
              >
                <Phone className="size-3.5" />
              </Button>
            </div>
          </Card>
        ))}
      </div>

      {/* Triage & SOS Logging */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Urgent Symptom Checklist */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2 text-destructive">
              <AlertTriangle className="size-5" />
              Critical Red-Flag Symptoms
            </CardTitle>
            <CardDescription>
              Any of these symptoms require instant hospital or emergency response:
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {[
              "Crushing chest pain radiating to left arm, neck, or jaw",
              "Severe difficulty breathing, gasping, or blue-tinted lips",
              "Face drooping, arm weakness, or slurred speech (Signs of Stroke)",
              "Sudden loss of consciousness or non-responsive individual",
              "Uncontrolled arterial bleeding that doesn't stop with pressure",
              "Severe allergic reaction with throat swelling or anaphylaxis",
            ].map((symptom, idx) => (
              <div
                key={idx}
                className="flex items-start gap-3 rounded-xl border border-destructive/20 bg-destructive/5 p-3 text-xs font-medium text-foreground"
              >
                <span className="flex size-5 shrink-0 items-center justify-center rounded-full bg-destructive text-primary-foreground font-bold text-[10px]">
                  !
                </span>
                <span>{symptom}</span>
              </div>
            ))}
          </CardContent>
        </Card>

        {/* SOS Alert Pathway */}
        <Card className="flex flex-col">
          <CardHeader>
            <CardTitle className="text-lg">Activate AMRIT Emergency Pathway</CardTitle>
            <CardDescription>
              Log your emergency directly with the AMRIT backend server to initiate clinical triage logging.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex-1 space-y-4">
            {error && (
              <div className="flex items-center gap-2 rounded-xl bg-destructive/10 p-3 text-xs text-destructive">
                <AlertCircle className="size-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            {response && (
              <div className="rounded-xl border border-primary/30 bg-primary/10 p-4 space-y-2 text-xs">
                <div className="flex items-center gap-2 font-bold text-primary text-sm">
                  <CheckCircle2 className="size-5" />
                  <span>Emergency Pathway Activated on AMRIT</span>
                </div>
                <p className="text-foreground">
                  Status: <strong className="uppercase">{response.status}</strong> — {response.message}
                </p>
                <p className="text-muted-foreground">
                  Patient ID: #{response.user_id} · Keep phone line free for responders.
                </p>
              </div>
            )}

            <div className="space-y-2">
              <label htmlFor="emergency-desc" className="text-xs font-semibold text-muted-foreground">
                Brief Description of Current Condition (Optional)
              </label>
              <Textarea
                id="emergency-desc"
                placeholder="e.g. Sudden severe chest pain, dizzy, sweating..."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                rows={3}
                disabled={submitting}
              />
            </div>

            <div className="flex flex-col gap-2 pt-2">
              <Button
                variant="destructive"
                size="lg"
                onClick={() => handleTriggerEmergency()}
                disabled={submitting}
                className="h-12 w-full font-bold shadow-md"
              >
                {submitting ? <Spinner data-icon="inline-start" /> : <Siren data-icon="inline-start" />}
                {submitting ? "Activating Emergency Pathway..." : "Trigger Emergency Pathway"}
              </Button>

              <p className="text-center text-[11px] text-muted-foreground">
                This transmits an emergency record to the backend and logs immediate triage coordinates.
              </p>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
