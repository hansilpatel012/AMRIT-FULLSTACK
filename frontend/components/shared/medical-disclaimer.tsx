import { Info } from "lucide-react"
import { cn } from "@/lib/utils"

export function MedicalDisclaimer({ children, className }: { children?: React.ReactNode; className?: string }) {
  return (
    <p className={cn("flex items-start gap-2 text-xs leading-relaxed text-muted-foreground", className)}>
      <Info className="mt-0.5 size-3.5 shrink-0" aria-hidden="true" />
      <span>
        {children ??
          "AMRIT provides general health guidance and is not a substitute for professional medical advice, diagnosis or treatment."}
      </span>
    </p>
  )
}
