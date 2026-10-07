import { Activity, FileHeart, ScanSearch, ShieldCheck, Syringe } from "lucide-react"
import { Logo } from "@/components/brand/logo"

const FEATURES = [
  { icon: Activity, title: "Symptom guidance", text: "Structured, safety-checked answers in English or Hindi." },
  { icon: FileHeart, title: "Health records", text: "Blood group, allergies and conditions in one place." },
  { icon: Syringe, title: "Vaccination tracker", text: "Never miss a dose with upcoming reminders." },
  { icon: ScanSearch, title: "Image analysis", text: "AI observations on skin or wound photos." },
]

export function LoginShowcase() {
  return (
    <aside className="relative hidden overflow-hidden bg-brand-gradient text-primary-foreground lg:flex lg:flex-col lg:justify-between lg:p-12">
      <div className="pointer-events-none absolute inset-0 bg-soft-grid opacity-60" aria-hidden="true" />
      <div className="relative">
        <Logo inverted />
      </div>

      <div className="relative flex max-w-lg flex-col gap-8">
        <div className="flex flex-col gap-4">
          <p className="text-sm font-medium tracking-wide text-primary-foreground/75 uppercase">
            AI Medical Response &amp; Intelligent Triage
          </p>
          <h1 className="text-4xl leading-tight font-bold text-balance">
            Calm, careful health guidance — whenever you need it.
          </h1>
          <p className="text-base leading-relaxed text-pretty text-primary-foreground/80">
            AMRIT helps you understand symptoms, keep your health information organised and recognise when it&apos;s
            time to seek urgent care.
          </p>
        </div>

        <ul className="grid gap-3 sm:grid-cols-2">
          {FEATURES.map(({ icon: Icon, title, text }) => (
            <li
              key={title}
              className="flex flex-col gap-2 rounded-2xl bg-primary-foreground/10 p-4 ring-1 ring-primary-foreground/15 backdrop-blur-sm"
            >
              <Icon className="size-5" aria-hidden="true" />
              <span className="text-sm font-semibold">{title}</span>
              <span className="text-xs leading-relaxed text-primary-foreground/75">{text}</span>
            </li>
          ))}
        </ul>
      </div>

      <p className="relative flex items-center gap-2 text-xs text-primary-foreground/70">
        <ShieldCheck className="size-4" aria-hidden="true" />
        Privacy-first. AMRIT provides guidance, not a medical diagnosis.
      </p>
    </aside>
  )
}
