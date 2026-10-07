"use client"

import Link from "next/link"
import {
  FileHeart,
  MessageSquareHeart,
  Plus,
  ScanSearch,
  ShieldCheck,
  Siren,
  Syringe,
  ArrowRight,
  Calendar,
  AlertCircle,
  Activity,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { Badge } from "@/components/ui/badge"
import { RiskBadge } from "@/components/shared/risk-badge"
import { EmergencyBanner } from "@/components/shared/emergency-banner"
import {
  useCurrentUser,
  useHealthRecords,
  useVaccinations,
  useChatHistory,
  useVisionHistory,
} from "@/hooks/use-amrit-data"
import { formatDate, getFirstName, getGreeting } from "@/lib/format"

export default function DashboardPage() {
  const { data: user, isLoading: userLoading } = useCurrentUser()
  const { data: healthRecords, isLoading: recordsLoading } = useHealthRecords()
  const { data: vaccinations, isLoading: vaccinesLoading } = useVaccinations()
  const { data: chatHistory, isLoading: chatLoading } = useChatHistory()
  const { data: visionHistory, isLoading: visionLoading } = useVisionHistory()

  const firstName = getFirstName(user)
  const greeting = getGreeting()

  return (
    <div className="flex flex-col gap-8 pb-12">
      {/* Top Banner & Greetings */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-foreground">
            {userLoading ? <Skeleton className="h-9 w-60" /> : `${greeting}, ${firstName || "Patient"}`}
          </h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Welcome to your integrated healthcare dashboard. Monitor vitals, check symptoms, and track care.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button nativeButton={false} render={<Link href="/chat" />} className="h-10">
            <MessageSquareHeart data-icon="inline-start" />
            Ask AI Assistant
          </Button>
          <Button variant="outline" nativeButton={false} render={<Link href="/vision" />} className="h-10">
            <ScanSearch data-icon="inline-start" />
            Scan Image
          </Button>
        </div>
      </div>

      {/* Emergency Alert Widget */}
      <EmergencyBanner compact />

      {/* Overview Stat Cards */}
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <Card className="p-4 transition-all hover:shadow-sm">
          <div className="flex items-center gap-3">
            <div className="flex size-10 items-center justify-center rounded-xl bg-primary/10 text-primary">
              <FileHeart className="size-5" />
            </div>
            <div>
              <p className="text-xs font-medium text-muted-foreground">Health Records</p>
              <h3 className="text-2xl font-bold">
                {recordsLoading ? <Skeleton className="h-7 w-8" /> : healthRecords?.length ?? 0}
              </h3>
            </div>
          </div>
        </Card>

        <Card className="p-4 transition-all hover:shadow-sm">
          <div className="flex items-center gap-3">
            <div className="flex size-10 items-center justify-center rounded-xl bg-teal/15 text-teal">
              <Syringe className="size-5" />
            </div>
            <div>
              <p className="text-xs font-medium text-muted-foreground">Vaccinations</p>
              <h3 className="text-2xl font-bold">
                {vaccinesLoading ? <Skeleton className="h-7 w-8" /> : vaccinations?.length ?? 0}
              </h3>
            </div>
          </div>
        </Card>

        <Card className="p-4 transition-all hover:shadow-sm">
          <div className="flex items-center gap-3">
            <div className="flex size-10 items-center justify-center rounded-xl bg-info/10 text-info">
              <MessageSquareHeart className="size-5" />
            </div>
            <div>
              <p className="text-xs font-medium text-muted-foreground">AI Chats</p>
              <h3 className="text-2xl font-bold">
                {chatLoading ? <Skeleton className="h-7 w-8" /> : chatHistory?.length ?? 0}
              </h3>
            </div>
          </div>
        </Card>

        <Card className="p-4 transition-all hover:shadow-sm">
          <div className="flex items-center gap-3">
            <div className="flex size-10 items-center justify-center rounded-xl bg-warning/15 text-warning">
              <ScanSearch className="size-5" />
            </div>
            <div>
              <p className="text-xs font-medium text-muted-foreground">Vision Scans</p>
              <h3 className="text-2xl font-bold">
                {visionLoading ? <Skeleton className="h-7 w-8" /> : visionHistory?.length ?? 0}
              </h3>
            </div>
          </div>
        </Card>
      </div>

      {/* Main Grid: Health Records & Recent Activity */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Recent Health Records */}
        <Card className="flex flex-col">
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle className="text-lg">Recent Health Records</CardTitle>
              <CardDescription>Your clinical history, allergies, and diagnoses</CardDescription>
            </div>
            <Button variant="ghost" size="sm" nativeButton={false} render={<Link href="/health-records" />}>
              View all <ArrowRight className="size-4" />
            </Button>
          </CardHeader>
          <CardContent className="flex-1">
            {recordsLoading ? (
              <div className="space-y-3">
                <Skeleton className="h-16 w-full rounded-xl" />
                <Skeleton className="h-16 w-full rounded-xl" />
              </div>
            ) : healthRecords && healthRecords.length > 0 ? (
              <div className="divide-y divide-border">
                {healthRecords.slice(0, 3).map((rec, i) => (
                  <div key={rec.id ?? i} className="py-3 first:pt-0 last:pb-0">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        {rec.bloodGroup && (
                          <Badge variant="outline" className="font-semibold text-primary">
                            Blood: {rec.bloodGroup}
                          </Badge>
                        )}
                        <span className="text-xs text-muted-foreground">
                          {rec.createdAt ? formatDate(rec.createdAt) : "Recorded"}
                        </span>
                      </div>
                    </div>
                    {rec.conditions.length > 0 && (
                      <p className="mt-1 text-sm font-medium text-foreground">
                        Conditions: {rec.conditions.join(", ")}
                      </p>
                    )}
                    {rec.allergies.length > 0 && (
                      <p className="text-xs text-destructive">
                        Allergies: {rec.allergies.join(", ")}
                      </p>
                    )}
                    {rec.notes && (
                      <p className="mt-1 text-xs text-muted-foreground line-clamp-1">{rec.notes}</p>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center py-8 text-center">
                <FileHeart className="size-10 text-muted-foreground/40" />
                <p className="mt-2 text-sm font-medium text-muted-foreground">No health records yet</p>
                <Button variant="outline" size="sm" className="mt-3" nativeButton={false} render={<Link href="/health-records" />}>
                  <Plus data-icon="inline-start" /> Add First Record
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Immunization & Vaccinations Preview */}
        <Card className="flex flex-col">
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle className="text-lg">Immunization Schedule</CardTitle>
              <CardDescription>Vaccines administered and upcoming dues</CardDescription>
            </div>
            <Button variant="ghost" size="sm" nativeButton={false} render={<Link href="/vaccinations" />}>
              View all <ArrowRight className="size-4" />
            </Button>
          </CardHeader>
          <CardContent className="flex-1">
            {vaccinesLoading ? (
              <div className="space-y-3">
                <Skeleton className="h-16 w-full rounded-xl" />
                <Skeleton className="h-16 w-full rounded-xl" />
              </div>
            ) : vaccinations && vaccinations.length > 0 ? (
              <div className="divide-y divide-border">
                {vaccinations.slice(0, 3).map((vac, i) => (
                  <div key={vac.id ?? i} className="flex items-center justify-between py-3 first:pt-0 last:pb-0">
                    <div>
                      <p className="text-sm font-semibold text-foreground">{vac.vaccine_name}</p>
                      <div className="flex items-center gap-2 mt-0.5 text-xs text-muted-foreground">
                        <Calendar className="size-3.5" />
                        <span>Date: {vac.vaccination_date ? formatDate(vac.vaccination_date) : "N/A"}</span>
                        {vac.next_due && (
                          <span className="text-primary font-medium">· Next: {formatDate(vac.next_due)}</span>
                        )}
                      </div>
                    </div>
                    <Badge variant={vac.status.toLowerCase().includes("completed") ? "default" : "secondary"}>
                      {vac.status}
                    </Badge>
                  </div>
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center py-8 text-center">
                <Syringe className="size-10 text-muted-foreground/40" />
                <p className="mt-2 text-sm font-medium text-muted-foreground">No vaccines logged</p>
                <Button variant="outline" size="sm" className="mt-3" nativeButton={false} render={<Link href="/vaccinations" />}>
                  <Plus data-icon="inline-start" /> Log Vaccine
                </Button>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* AI Consultations & Vision Screenings */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Recent AI Chat Queries */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle className="text-lg">Recent AI Consultations</CardTitle>
              <CardDescription>Symptom inquiries and health guidance history</CardDescription>
            </div>
            <Button variant="ghost" size="sm" nativeButton={false} render={<Link href="/chat" />}>
              Open Chat <ArrowRight className="size-4" />
            </Button>
          </CardHeader>
          <CardContent>
            {chatLoading ? (
              <div className="space-y-3">
                <Skeleton className="h-14 w-full rounded-xl" />
                <Skeleton className="h-14 w-full rounded-xl" />
              </div>
            ) : chatHistory && chatHistory.length > 0 ? (
              <div className="space-y-3">
                {chatHistory.slice(0, 3).map((item) => (
                  <div key={item.id} className="rounded-xl border border-border p-3">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium line-clamp-1">{item.message}</p>
                      <RiskBadge level={item.riskLevel} />
                    </div>
                    {item.answer?.summary && (
                      <p className="mt-1 text-xs text-muted-foreground line-clamp-1">
                        {item.answer.summary}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center py-8 text-center">
                <MessageSquareHeart className="size-10 text-muted-foreground/40" />
                <p className="mt-2 text-sm font-medium text-muted-foreground">No previous consultations</p>
                <Button size="sm" className="mt-3" nativeButton={false} render={<Link href="/chat" />}>
                  Start New Chat
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Vision Screening History */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle className="text-lg">Recent Vision Screenings</CardTitle>
              <CardDescription>Visual assessments and observational summaries</CardDescription>
            </div>
            <Button variant="ghost" size="sm" nativeButton={false} render={<Link href="/vision" />}>
              Scan new <ArrowRight className="size-4" />
            </Button>
          </CardHeader>
          <CardContent>
            {visionLoading ? (
              <div className="space-y-3">
                <Skeleton className="h-14 w-full rounded-xl" />
                <Skeleton className="h-14 w-full rounded-xl" />
              </div>
            ) : visionHistory && visionHistory.length > 0 ? (
              <div className="space-y-3">
                {visionHistory.slice(0, 3).map((item, i) => (
                  <div key={item.id ?? i} className="rounded-xl border border-border p-3">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium line-clamp-1">
                        {item.observation || "Medical Image Screening"}
                      </p>
                      <RiskBadge level={item.riskLevel} />
                    </div>
                    {item.nextStep && (
                      <p className="mt-1 text-xs text-muted-foreground line-clamp-1">
                        Recommendation: {item.nextStep}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center py-8 text-center">
                <ScanSearch className="size-10 text-muted-foreground/40" />
                <p className="mt-2 text-sm font-medium text-muted-foreground">No scans analyzed yet</p>
                <Button variant="outline" size="sm" className="mt-3" nativeButton={false} render={<Link href="/vision" />}>
                  Upload Image
                </Button>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
