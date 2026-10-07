"use client"

import { useState } from "react"
import Link from "next/link"
import { Menu, Siren } from "lucide-react"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle, SheetTrigger } from "@/components/ui/sheet"
import { SidebarBody } from "@/components/layout/app-sidebar"
import { UserMenu } from "@/components/layout/user-menu"
import { LanguageToggle } from "@/components/shared/language-toggle"
import { ThemeToggle } from "@/components/shared/theme-toggle"
import { DEMO_MODE } from "@/lib/config"

export function AppTopbar() {
  const [open, setOpen] = useState(false)

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center gap-3 border-b bg-background/85 px-4 backdrop-blur-md sm:px-6">
      <Sheet open={open} onOpenChange={setOpen}>
        <SheetTrigger render={<Button variant="ghost" size="icon-lg" className="lg:hidden" aria-label="Open navigation" />}>
          <Menu />
        </SheetTrigger>
        <SheetContent side="left" className="w-72 p-0">
          <SheetHeader className="sr-only">
            <SheetTitle>Navigation</SheetTitle>
            <SheetDescription>AMRIT sections</SheetDescription>
          </SheetHeader>
          <SidebarBody onNavigate={() => setOpen(false)} />
        </SheetContent>
      </Sheet>

      {DEMO_MODE ? <Badge variant="secondary">Demo mode</Badge> : null}

      <div className="ml-auto flex items-center gap-2 sm:gap-3">
        <ThemeToggle />
        <LanguageToggle className="hidden sm:flex" />
        <Button
          variant="destructive"
          size="lg"
          nativeButton={false}
          render={<Link href="/emergency" />}
          className="font-semibold"
        >
          <Siren data-icon="inline-start" />
          <span className="hidden sm:inline">Emergency</span>
          <span className="sr-only sm:hidden">Emergency help</span>
        </Button>
        <UserMenu />
      </div>
    </header>
  )
}
