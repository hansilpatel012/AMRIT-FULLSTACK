import type { Metadata } from "next"
import { LoginForm } from "@/components/auth/login-form"
import { LoginShowcase } from "@/components/auth/login-showcase"
import { ThemeToggle } from "@/components/shared/theme-toggle"

export const metadata: Metadata = {
  title: "Sign in",
  description: "Sign in to AMRIT, your AI-powered healthcare companion.",
}

export default function LoginPage() {
  return (
    <main className="relative grid min-h-svh lg:grid-cols-[1.05fr_1fr]">
      <div className="absolute top-4 right-4 z-20">
        <ThemeToggle />
      </div>
      <LoginShowcase />
      <section className="flex items-center justify-center px-5 py-10 sm:px-10">
        <LoginForm />
      </section>
    </main>
  )
}
