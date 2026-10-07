import {
  FileHeart,
  LayoutDashboard,
  MessageSquareHeart,
  ScanSearch,
  Siren,
  Syringe,
  UserRound,
  type LucideIcon,
} from "lucide-react"

export interface NavItem {
  href: string
  label: string
  icon: LucideIcon
  emphasis?: "danger"
}

export const NAV_ITEMS: NavItem[] = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/chat", label: "AI Health Chat", icon: MessageSquareHeart },
  { href: "/health-records", label: "Health Records", icon: FileHeart },
  { href: "/vaccinations", label: "Vaccinations", icon: Syringe },
  { href: "/vision", label: "Image Analysis", icon: ScanSearch },
  { href: "/emergency", label: "Emergency Help", icon: Siren, emphasis: "danger" },
  { href: "/profile", label: "Profile", icon: UserRound },
]
