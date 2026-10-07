"use client"

import { useState } from "react"
import { mutate } from "swr"
import {
  Syringe,
  Plus,
  Calendar,
  CheckCircle2,
  Clock,
  AlertCircle,
  ShieldCheck,
  Search,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Spinner } from "@/components/ui/spinner"
import { Skeleton } from "@/components/ui/skeleton"
import { Field, FieldLabel } from "@/components/ui/field"
import { useVaccinations, SWR_KEYS } from "@/hooks/use-amrit-data"
import { createVaccination, getErrorMessage } from "@/lib/api"
import { formatDate } from "@/lib/format"

export default function VaccinationsPage() {
  const { data: vaccinations, isLoading, error } = useVaccinations()
  const [showAddForm, setShowAddForm] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState<string | null>(null)
  const [submitSuccess, setSubmitSuccess] = useState(false)
  const [search, setSearch] = useState("")

  // Form states
  const [vaccineName, setVaccineName] = useState("")
  const [vaccinationDate, setVaccinationDate] = useState("")
  const [status, setStatus] = useState("Completed")
  const [nextDue, setNextDue] = useState("")

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!vaccineName.trim() || !vaccinationDate) {
      setSubmitError("Vaccine name and date are required.")
      return
    }

    setSubmitting(true)
    setSubmitError(null)

    try {
      await createVaccination({
        vaccine_name: vaccineName.trim(),
        vaccination_date: vaccinationDate,
        status: status,
        next_due: nextDue || undefined,
      })
      await mutate(SWR_KEYS.vaccinations)
      setSubmitSuccess(true)
      setVaccineName("")
      setVaccinationDate("")
      setStatus("Completed")
      setNextDue("")
      setTimeout(() => {
        setShowAddForm(false)
        setSubmitSuccess(false)
      }, 1200)
    } catch (err) {
      setSubmitError(getErrorMessage(err))
    } finally {
      setSubmitting(false)
    }
  }

  const filteredVaccines = vaccinations?.filter((v) => {
    if (!search.trim()) return true
    const q = search.toLowerCase()
    return v.vaccine_name.toLowerCase().includes(q) || v.status.toLowerCase().includes(q)
  })

  return (
    <div className="flex flex-col gap-6 pb-12">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <div className="flex size-11 items-center justify-center rounded-2xl bg-teal/15 text-teal">
            <Syringe className="size-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Vaccination Tracker</h1>
            <p className="text-sm text-muted-foreground">
              Monitor immunization history, upcoming booster doses, and schedules
            </p>
          </div>
        </div>

        <Button onClick={() => setShowAddForm(!showAddForm)} className="h-10">
          <Plus data-icon="inline-start" />
          {showAddForm ? "Close Form" : "Log Vaccination"}
        </Button>
      </div>

      {/* Add Form */}
      {showAddForm && (
        <Card className="border-teal/30 shadow-md animate-rise">
          <CardHeader>
            <CardTitle className="text-lg">Log Administered Vaccine</CardTitle>
            <CardDescription>
              Record immunizations to keep your national health record up to date.
            </CardDescription>
          </CardHeader>
          <CardContent>
            {submitSuccess ? (
              <div className="flex items-center gap-2 rounded-xl bg-primary/10 p-4 text-sm font-semibold text-primary">
                <CheckCircle2 className="size-5" />
                Vaccination successfully recorded and synced with AMRIT database!
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-4">
                {submitError && (
                  <div className="flex items-center gap-2 rounded-xl bg-destructive/10 p-3 text-xs text-destructive">
                    <AlertCircle className="size-4 shrink-0" />
                    <span>{submitError}</span>
                  </div>
                )}

                <div className="grid gap-4 sm:grid-cols-2">
                  <Field>
                    <FieldLabel htmlFor="vaccine_name">Vaccine Name *</FieldLabel>
                    <Input
                      id="vaccine_name"
                      placeholder="e.g. Hepatitis B, COVID-19 Booster, Tdap, MMR"
                      value={vaccineName}
                      onChange={(e) => setVaccineName(e.target.value)}
                      required
                    />
                  </Field>

                  <Field>
                    <FieldLabel htmlFor="vaccination_date">Date Administered *</FieldLabel>
                    <Input
                      id="vaccination_date"
                      type="date"
                      value={vaccinationDate}
                      onChange={(e) => setVaccinationDate(e.target.value)}
                      required
                    />
                  </Field>
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  <Field>
                    <FieldLabel htmlFor="status">Dose Status</FieldLabel>
                    <select
                      id="status"
                      value={status}
                      onChange={(e) => setStatus(e.target.value)}
                      className="h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-sm shadow-xs outline-none focus-visible:ring-3 focus-visible:ring-ring/50"
                    >
                      <option value="Completed">Completed</option>
                      <option value="Scheduled">Scheduled</option>
                      <option value="Pending">Pending</option>
                    </select>
                  </Field>

                  <Field>
                    <FieldLabel htmlFor="next_due">Next Due / Booster Date (Optional)</FieldLabel>
                    <Input
                      id="next_due"
                      type="date"
                      value={nextDue}
                      onChange={(e) => setNextDue(e.target.value)}
                    />
                  </Field>
                </div>

                <div className="flex justify-end gap-2 pt-2">
                  <Button type="button" variant="outline" onClick={() => setShowAddForm(false)}>
                    Cancel
                  </Button>
                  <Button type="submit" disabled={submitting}>
                    {submitting ? <Spinner data-icon="inline-start" /> : <Plus data-icon="inline-start" />}
                    {submitting ? "Recording..." : "Record Vaccine"}
                  </Button>
                </div>
              </form>
            )}
          </CardContent>
        </Card>
      )}

      {/* Search Bar */}
      <div className="relative max-w-sm">
        <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search by vaccine name or status..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="pl-9 h-10"
        />
      </div>

      {/* Vaccinations List */}
      {isLoading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <Skeleton className="h-36 rounded-2xl" />
          <Skeleton className="h-36 rounded-2xl" />
          <Skeleton className="h-36 rounded-2xl" />
        </div>
      ) : filteredVaccines && filteredVaccines.length > 0 ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {filteredVaccines.map((v) => (
            <Card key={v.id} className="transition-all hover:shadow-md">
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <ShieldCheck className="size-4 text-teal" />
                    <CardTitle className="text-base font-bold">{v.vaccine_name}</CardTitle>
                  </div>
                  <Badge
                    variant={
                      v.status.toLowerCase().includes("completed")
                        ? "default"
                        : v.status.toLowerCase().includes("scheduled")
                          ? "secondary"
                          : "outline"
                    }
                  >
                    {v.status}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent className="space-y-2 text-xs">
                <div className="flex items-center gap-2 text-muted-foreground">
                  <Calendar className="size-3.5" />
                  <span>Administered: {v.vaccination_date ? formatDate(v.vaccination_date) : "N/A"}</span>
                </div>
                {v.next_due ? (
                  <div className="flex items-center gap-2 font-medium text-primary">
                    <Clock className="size-3.5" />
                    <span>Next Due: {formatDate(v.next_due)}</span>
                  </div>
                ) : (
                  <div className="text-muted-foreground/70">No booster currently scheduled</div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-border py-16 text-center">
          <Syringe className="size-12 text-muted-foreground/30" />
          <h3 className="mt-3 text-base font-bold text-foreground">No Vaccinations Recorded</h3>
          <p className="mt-1 text-sm text-muted-foreground max-w-sm">
            {search ? "No vaccines match your query." : "Keep track of your immunizations and booster reminders."}
          </p>
          {!showAddForm && (
            <Button onClick={() => setShowAddForm(true)} size="sm" className="mt-4">
              <Plus data-icon="inline-start" /> Log First Vaccine
            </Button>
          )}
        </div>
      )}
    </div>
  )
}
