"use client"

import { useEffect, useSyncExternalStore } from "react"
import { useRouter } from "next/navigation"
import { Spinner } from "@/components/ui/spinner"
import { getToken, subscribeToAuth } from "@/lib/auth"

const getServerSnapshot = () => undefined

export function AuthGuard({ children }: { children: React.ReactNode }) {
  const router = useRouter()
  const token = useSyncExternalStore(subscribeToAuth, getToken, getServerSnapshot)

  useEffect(() => {
    if (token === null) router.replace("/login")
  }, [token, router])

  if (!token) {
    return (
      <div className="flex min-h-svh items-center justify-center" role="status">
        <Spinner className="size-6 text-primary" />
        <span className="sr-only">Checking your session</span>
      </div>
    )
  }

  return <>{children}</>
}
