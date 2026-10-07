import { AlertTriangle, CircleCheck, CircleHelp, OctagonAlert } from "lucide-react"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import type { RiskLevel } from "@/lib/types"

const RISK_STYLES: Record<RiskLevel, { label: string; className: string; icon: typeof CircleCheck }> = {
  LOW: { label: "Low risk", className: "bg-primary/10 text-primary", icon: CircleCheck },
  MODERATE: { label: "Moderate risk", className: "bg-warning/12 text-warning", icon: AlertTriangle },
  HIGH: { label: "High risk", className: "bg-destructive text-primary-foreground", icon: OctagonAlert },
  UNKNOWN: { label: "Risk not assessed", className: "bg-muted text-muted-foreground", icon: CircleHelp },
}

export function RiskBadge({ level, className }: { level: RiskLevel; className?: string }) {
  const { label, className: tone, icon: Icon } = RISK_STYLES[level]
  return (
    <Badge className={cn("h-6 px-2.5", tone, className)}>
      <Icon data-icon="inline-start" aria-hidden="true" />
      {label}
    </Badge>
  )
}
