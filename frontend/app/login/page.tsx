import type { Metadata } from "next"
import { LoginForm } from "@/components/auth/login-form"
import { LoginShowcase } from "@/components/auth/login-showcase"

export const metadata: Metadata = {
  title: "Sign in",
  description: "Sign in to AMRIT, your AI-powered healthcare companion.",
}

export default function LoginPage() {
  return (
    <main className="grid min-h-svh lg:grid-cols-[1.05fr_1fr]">
      <LoginShowcase />
      <section className="flex items-center justify-center px-5 py-10 sm:px-10">
        <LoginForm />
      </section>
    </main>
  )
}
