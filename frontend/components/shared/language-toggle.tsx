"use client"

import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group"
import { LANGUAGES, useLanguage } from "@/components/providers/language-provider"
import type { Language } from "@/lib/types"

export function LanguageToggle({ className }: { className?: string }) {
  const { language, setLanguage } = useLanguage()

  return (
    <ToggleGroup
      aria-label="Response language"
      variant="outline"
      size="sm"
      value={[language]}
      onValueChange={(value) => {
        const next = value[0] as Language | undefined
        if (next) setLanguage(next)
      }}
      className={className}
    >
      {LANGUAGES.map((lang) => (
        <ToggleGroupItem key={lang.value} value={lang.value} aria-label={lang.label} className="px-2.5">
          {lang.value === "en" ? "EN" : lang.native}
        </ToggleGroupItem>
      ))}
    </ToggleGroup>
  )
}
