import Link from "next/link"
import { ShieldCheck } from "lucide-react"
import { Logo } from "@/components/brand/logo"
import { NavLinks } from "@/components/layout/nav-links"

export function SidebarBody({ onNavigate }: { onNavigate?: () => void }) {
  return (
    <div className="flex h-full flex-col gap-6 p-4">
      <Link href="/dashboard" onClick={onNavigate} className="rounded-xl px-1 py-1 outline-none focus-visible:ring-3 focus-visible:ring-ring/50">
        <Logo />
        <span className="sr-only">Go to dashboard</span>
      </Link>
      <NavLinks onNavigate={onNavigate} />
      <div className="mt-auto flex flex-col gap-2 rounded-2xl bg-accent p-4 text-accent-foreground">
        <span className="flex items-center gap-2 text-sm font-semibold">
          <ShieldCheck className="size-4" aria-hidden="true" />
          Guidance, not diagnosis
        </span>
        <p className="text-xs leading-relaxed text-accent-foreground/80">
          Always consult a qualified healthcare professional for medical decisions.
        </p>
      </div>
    </div>
  )
}

export function AppSidebar() {
  return (
    <aside className="sticky top-0 hidden h-svh w-64 shrink-0 border-r bg-card lg:block">
      <SidebarBody />
    </aside>
  )
}
