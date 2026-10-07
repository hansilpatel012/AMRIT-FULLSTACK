import { Phone, Siren } from "lucide-react"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"

export function EmergencyBanner({ className, compact = false }: { className?: string; compact?: boolean }) {
  return (
    <div
      role="alert"
      className={cn(
        "flex flex-col gap-3 rounded-2xl bg-destructive p-4 text-primary-foreground shadow-sm sm:flex-row sm:items-center sm:justify-between",
        className,
      )}
    >
      <div className="flex items-start gap-3">
        <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-primary-foreground/15">
          <Siren className="size-5 animate-pulse" aria-hidden="true" />
        </span>
        <div className="flex flex-col gap-0.5">
          <p className="text-sm font-bold">This may be a medical emergency</p>
          {!compact ? (
            <p className="text-sm text-primary-foreground/85">
              Seek immediate medical help. Call emergency services or go to the nearest hospital now.
            </p>
          ) : null}
        </div>
      </div>
      <div className="flex shrink-0 flex-wrap gap-2">
        <Button
          size="lg"
          nativeButton={false}
          render={<a href="tel:112" />}
          className="bg-primary-foreground font-semibold text-destructive hover:bg-primary-foreground/90"
        >
          <Phone data-icon="inline-start" />
          Call 112
        </Button>
        <Button
          size="lg"
          nativeButton={false}
          render={<a href="tel:108" />}
          className="bg-primary-foreground/15 font-semibold text-primary-foreground hover:bg-primary-foreground/25"
        >
          Ambulance 108
        </Button>
      </div>
    </div>
  )
}
