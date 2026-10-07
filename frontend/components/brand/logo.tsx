import { HeartPulse } from "lucide-react"
import { cn } from "@/lib/utils"

export function LogoMark({ className }: { className?: string }) {
  return (
    <span
      className={cn(
        "flex size-9 items-center justify-center rounded-xl bg-brand-gradient text-primary-foreground shadow-sm",
        className,
      )}
      aria-hidden="true"
    >
      <HeartPulse className="size-5" strokeWidth={2.25} />
    </span>
  )
}

export function Logo({ className, inverted = false }: { className?: string; inverted?: boolean }) {
  return (
    <span className={cn("flex items-center gap-2.5", className)}>
      <LogoMark className={inverted ? "bg-none bg-primary-foreground/15 ring-1 ring-primary-foreground/25" : undefined} />
      <span className="flex flex-col leading-none">
        <span
          className={cn(
            "text-lg font-bold tracking-tight",
            inverted ? "text-primary-foreground" : "text-foreground",
          )}
        >
          AMRIT
        </span>
        <span
          className={cn(
            "text-[0.65rem] font-medium tracking-wide uppercase",
            inverted ? "text-primary-foreground/70" : "text-muted-foreground",
          )}
        >
          Health Companion
        </span>
      </span>
    </span>
  )
}
