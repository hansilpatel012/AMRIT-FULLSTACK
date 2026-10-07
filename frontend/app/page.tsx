"use client"

import { useEffect } from "react"
import { useRouter } from "next/navigation"
import { Spinner } from "@/components/ui/spinner"
import { isAuthenticated } from "@/lib/auth"

export default function Home() {
  const router = useRouter()

  useEffect(() => {
    router.replace(isAuthenticated() ? "/dashboard" : "/login")
  }, [router])

  return (
    <main className="flex min-h-svh items-center justify-center">
      <Spinner className="size-6 text-primary" />
      <span className="sr-only">Loading AMRIT</span>
    </main>
  )
}
