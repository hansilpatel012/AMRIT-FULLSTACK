"use client"

import { useState } from "react"
import { mutate } from "swr"
import {
  FileHeart,
  Plus,
  AlertCircle,
  Search,
  CheckCircle2,
  Calendar,
  Activity,
  Heart,
  Trash2,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Badge } from "@/components/ui/badge"
import { Spinner } from "@/components/ui/spinner"
import { Skeleton } from "@/components/ui/skeleton"
import { Field, FieldLabel, FieldGroup } from "@/components/ui/field"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { useHealthRecords, SWR_KEYS } from "@/hooks/use-amrit-data"
import { createHealthRecord, deleteHealthRecord, getErrorMessage } from "@/lib/api"
import { formatDate } from "@/lib/format"
import { toast } from "sonner"
import type { HealthRecord } from "@/lib/types"

export default function HealthRecordsPage() {
  const { data: records, isLoading, error } = useHealthRecords()
  const [showAddForm, setShowAddForm] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState<string | null>(null)
  const [submitSuccess, setSubmitSuccess] = useState(false)
  const [search, setSearch] = useState("")

  // Delete state
  const [recordToDelete, setRecordToDelete] = useState<HealthRecord | null>(null)
  const [deleting, setDeleting] = useState(false)
  const [deleteError, setDeleteError] = useState<string | null>(null)

  // Form fields
  const [bloodGroup, setBloodGroup] = useState("")
  const [allergies, setAllergies] = useState("")
  const [conditions, setConditions] = useState("")
  const [notes, setNotes] = useState("")

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setSubmitting(true)
    setSubmitError(null)

    try {
      await createHealthRecord({
        blood_group: bloodGroup.trim(),
        allergies: allergies.trim(),
        conditions: conditions.trim(),
        notes: notes.trim(),
      })
      await mutate(SWR_KEYS.healthRecords)
      setSubmitSuccess(true)
      toast.success("Health record added successfully")
      setBloodGroup("")
      setAllergies("")
      setConditions("")
      setNotes("")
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

  async function handleDeleteConfirm() {
    if (!recordToDelete || recordToDelete.id === undefined) return
    setDeleting(true)
    setDeleteError(null)

    try {
      await deleteHealthRecord(recordToDelete.id)
      await mutate(SWR_KEYS.healthRecords)
      toast.success("Health record deleted successfully")
      setRecordToDelete(null)
    } catch (err) {
      const msg = getErrorMessage(err)
      setDeleteError(msg)
      toast.error(msg)
    } finally {
      setDeleting(false)
    }
  }

  const filteredRecords = records?.filter((r) => {
    if (!search.trim()) return true
    const q = search.toLowerCase()
    return (
      (r.bloodGroup && r.bloodGroup.toLowerCase().includes(q)) ||
      r.conditions.some((c) => c.toLowerCase().includes(q)) ||
      r.allergies.some((a) => a.toLowerCase().includes(q)) ||
      (r.notes && r.notes.toLowerCase().includes(q))
    )
  })

  return (
    <div className="flex flex-col gap-6 pb-12">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <div className="flex size-11 items-center justify-center rounded-2xl bg-primary/10 text-primary">
            <FileHeart className="size-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Health Records</h1>
            <p className="text-sm text-muted-foreground">
              Personal clinical history, blood group, allergies, and chronic conditions
            </p>
          </div>
        </div>

        <Button onClick={() => setShowAddForm(!showAddForm)} className="h-10">
          <Plus data-icon="inline-start" />
          {showAddForm ? "Close Form" : "Add Health Record"}
        </Button>
      </div>

      {/* Add Health Record Card / Form */}
      {showAddForm && (
        <Card className="border-primary/30 shadow-md animate-rise">
          <CardHeader>
            <CardTitle className="text-lg">Record Clinical Entry</CardTitle>
            <CardDescription>
              Enter accurate health information. All fields are securely stored in AMRIT.
            </CardDescription>
          </CardHeader>
          <CardContent>
            {submitSuccess ? (
              <div className="flex items-center gap-2 rounded-xl bg-primary/10 p-4 text-sm font-semibold text-primary">
                <CheckCircle2 className="size-5" />
                Health record successfully created and synchronized with database!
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
                    <FieldLabel htmlFor="blood_group">Blood Group</FieldLabel>
                    <Input
                      id="blood_group"
                      placeholder="e.g. O+, A+, B-, AB+"
                      value={bloodGroup}
                      onChange={(e) => setBloodGroup(e.target.value)}
                    />
                  </Field>

                  <Field>
                    <FieldLabel htmlFor="allergies">Allergies (comma-separated)</FieldLabel>
                    <Input
                      id="allergies"
                      placeholder="e.g. Penicillin, Peanuts, Sulfa"
                      value={allergies}
                      onChange={(e) => setAllergies(e.target.value)}
                    />
                  </Field>
                </div>

                <Field>
                  <FieldLabel htmlFor="conditions">Known Medical Conditions</FieldLabel>
                  <Input
                    id="conditions"
                    placeholder="e.g. Asthma, Hypertension, Diabetes Type 2"
                    value={conditions}
                    onChange={(e) => setConditions(e.target.value)}
                  />
                </Field>

                <Field>
                  <FieldLabel htmlFor="notes">Clinical Notes & Observations</FieldLabel>
                  <Textarea
                    id="notes"
                    placeholder="Additional clinical notes, dosage instructions, or family history..."
                    rows={3}
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                  />
                </Field>

                <div className="flex justify-end gap-2 pt-2">
                  <Button type="button" variant="outline" onClick={() => setShowAddForm(false)}>
                    Cancel
                  </Button>
                  <Button type="submit" disabled={submitting}>
                    {submitting ? <Spinner data-icon="inline-start" /> : <Plus data-icon="inline-start" />}
                    {submitting ? "Saving record..." : "Save Record"}
                  </Button>
                </div>
              </form>
            )}
          </CardContent>
        </Card>
      )}

      {/* Filter and Search Bar */}
      <div className="relative max-w-sm">
        <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="Search records, allergies, or conditions..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="pl-9 h-10"
        />
      </div>

      {/* Records Listing */}
      {isLoading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <Skeleton className="h-44 rounded-2xl" />
          <Skeleton className="h-44 rounded-2xl" />
          <Skeleton className="h-44 rounded-2xl" />
        </div>
      ) : filteredRecords && filteredRecords.length > 0 ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {filteredRecords.map((record) => (
            <Card key={record.id} className="transition-all hover:shadow-md">
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between gap-2">
                  {record.bloodGroup ? (
                    <Badge variant="outline" className="font-bold text-primary border-primary/30">
                      Blood Group: {record.bloodGroup}
                    </Badge>
                  ) : (
                    <Badge variant="secondary">Health Record</Badge>
                  )}
                  <div className="flex items-center gap-1.5">
                    <span className="text-xs text-muted-foreground">
                      {record.createdAt ? formatDate(record.createdAt) : "Recorded"}
                    </span>
                    {record.id !== undefined && (
                      <Button
                        type="button"
                        variant="ghost"
                        size="icon-xs"
                        onClick={() => {
                          setDeleteError(null)
                          setRecordToDelete(record)
                        }}
                        className="text-muted-foreground/60 hover:text-destructive hover:bg-destructive/10 transition-colors"
                        title="Delete health record"
                        aria-label="Delete health record"
                      >
                        <Trash2 className="size-3.5" />
                      </Button>
                    )}
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-3 text-sm">
                {record.conditions && record.conditions.length > 0 && (
                  <div>
                    <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">
                      Conditions
                    </p>
                    <div className="mt-1 flex flex-wrap gap-1">
                      {record.conditions.map((c, idx) => (
                        <Badge key={idx} variant="secondary" className="text-xs">
                          {c}
                        </Badge>
                      ))}
                    </div>
                  </div>
                )}

                {record.allergies && record.allergies.length > 0 && (
                  <div>
                    <p className="text-xs font-semibold text-destructive uppercase tracking-wider">
                      Allergies
                    </p>
                    <div className="mt-1 flex flex-wrap gap-1">
                      {record.allergies.map((a, idx) => (
                        <span
                          key={idx}
                          className="rounded-md bg-destructive/10 px-2 py-0.5 text-xs font-medium text-destructive"
                        >
                          {a}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {record.notes && (
                  <div>
                    <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">
                      Notes
                    </p>
                    <p className="mt-0.5 text-xs text-foreground/80 leading-relaxed">{record.notes}</p>
                  </div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      ) : (
        <div className="flex flex-col items-center justify-center rounded-2xl border border-dashed border-border py-16 text-center">
          <FileHeart className="size-12 text-muted-foreground/30" />
          <h3 className="mt-3 text-base font-bold text-foreground">No Health Records Found</h3>
          <p className="mt-1 text-sm text-muted-foreground max-w-sm">
            {search ? "No records matched your search." : "Start building your medical history by adding your first record."}
          </p>
          {!showAddForm && (
            <Button onClick={() => setShowAddForm(true)} size="sm" className="mt-4">
              <Plus data-icon="inline-start" /> Add Record Now
            </Button>
          )}
        </div>
      )}

      {/* Delete Confirmation Dialog */}
      <Dialog
        open={Boolean(recordToDelete)}
        onOpenChange={(open) => {
          if (!open && !deleting) {
            setRecordToDelete(null)
            setDeleteError(null)
          }
        }}
      >
        <DialogContent className="sm:max-w-md">
          <DialogHeader>
            <div className="flex items-center gap-2 text-destructive mb-1">
              <div className="flex size-8 items-center justify-center rounded-lg bg-destructive/10 text-destructive">
                <Trash2 className="size-4" />
              </div>
              <DialogTitle className="text-lg font-bold">Delete Health Record</DialogTitle>
            </div>
            <DialogDescription className="text-xs text-muted-foreground">
              Are you sure you want to permanently delete this health record? This action will remove it from your clinical profile and cannot be undone.
            </DialogDescription>
          </DialogHeader>

          {recordToDelete && (
            <div className="rounded-xl border border-destructive/20 bg-destructive/5 p-3.5 space-y-2 text-xs">
              {recordToDelete.bloodGroup && (
                <div className="flex items-center gap-1.5">
                  <span className="font-semibold text-foreground">Blood Group:</span>
                  <Badge variant="outline" className="text-xs font-bold text-primary border-primary/30 py-0 h-5">
                    {recordToDelete.bloodGroup}
                  </Badge>
                </div>
              )}
              {recordToDelete.conditions && recordToDelete.conditions.length > 0 && (
                <div>
                  <span className="font-semibold text-foreground">Conditions: </span>
                  <span className="text-muted-foreground">{recordToDelete.conditions.join(", ")}</span>
                </div>
              )}
              {recordToDelete.allergies && recordToDelete.allergies.length > 0 && (
                <div>
                  <span className="font-semibold text-destructive">Allergies: </span>
                  <span className="text-destructive/90">{recordToDelete.allergies.join(", ")}</span>
                </div>
              )}
              {recordToDelete.notes && (
                <div>
                  <span className="font-semibold text-foreground">Notes: </span>
                  <span className="text-muted-foreground line-clamp-2">{recordToDelete.notes}</span>
                </div>
              )}
            </div>
          )}

          {deleteError && (
            <div className="flex items-center gap-2 rounded-xl bg-destructive/10 p-3 text-xs text-destructive">
              <AlertCircle className="size-4 shrink-0" />
              <span>{deleteError}</span>
            </div>
          )}

          <DialogFooter className="pt-2 sm:justify-end gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              disabled={deleting}
              onClick={() => {
                setRecordToDelete(null)
                setDeleteError(null)
              }}
            >
              Cancel
            </Button>
            <Button
              type="button"
              variant="destructive"
              size="sm"
              disabled={deleting}
              onClick={handleDeleteConfirm}
              className="gap-2"
            >
              {deleting ? (
                <>
                  <Spinner data-icon="inline-start" />
                  <span>Deleting...</span>
                </>
              ) : (
                <>
                  <Trash2 className="size-3.5" />
                  <span>Delete Record</span>
                </>
              )}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}

