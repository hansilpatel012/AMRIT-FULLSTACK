"use client"

import { useState, useRef } from "react"
import { mutate } from "swr"
import {
  ScanSearch,
  Upload,
  Image as ImageIcon,
  CheckCircle2,
  AlertCircle,
  Clock,
  Sparkles,
  Info,
  ShieldAlert,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Textarea } from "@/components/ui/textarea"
import { Spinner } from "@/components/ui/spinner"
import { Badge } from "@/components/ui/badge"
import { RiskBadge } from "@/components/shared/risk-badge"
import { MedicalDisclaimer } from "@/components/shared/medical-disclaimer"
import { useVisionHistory, SWR_KEYS } from "@/hooks/use-amrit-data"
import { analyzeVision, getErrorMessage } from "@/lib/api"
import type { VisionResult } from "@/lib/types"
import { formatDate } from "@/lib/format"

export default function VisionPage() {
  const { data: history, isLoading: historyLoading } = useVisionHistory()
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [analyzing, setAnalyzing] = useState(false)
  const [currentResult, setCurrentResult] = useState<VisionResult | null>(null)
  const [question, setQuestion] = useState("")
  const [error, setError] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  function handleFileSelect(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (!file) return

    if (!file.type.startsWith("image/")) {
      setError("Please select a valid image file (JPG, PNG, or WebP).")
      return
    }

    if (file.size > 5 * 1024 * 1024) {
      setError("Image size must be 5MB or less.")
      return
    }

    setError(null)
    setSelectedFile(file)
    setPreviewUrl(URL.createObjectURL(file))
    setCurrentResult(null)
  }

  async function handleAnalyze() {
    if (!selectedFile || analyzing) return

    setAnalyzing(true)
    setError(null)

    try {
      const res = await analyzeVision(selectedFile, question)
      setCurrentResult(res)
      await mutate(SWR_KEYS.visionHistory)
    } catch (err) {
      setError(getErrorMessage(err))
    } finally {
      setAnalyzing(false)
    }
  }

  function handleReset() {
    setSelectedFile(null)
    setPreviewUrl(null)
    setCurrentResult(null)
    setQuestion("")
    setError(null)
    if (fileInputRef.current) fileInputRef.current.value = ""
  }

  return (
    <div className="flex flex-col gap-6 pb-12">
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="flex size-11 items-center justify-center rounded-2xl bg-warning/15 text-warning">
          <ScanSearch className="size-6" />
        </div>
        <div>
          <h1 className="text-2xl font-bold tracking-tight">AI Vision Analysis</h1>
          <p className="text-sm text-muted-foreground">
            Upload images for clinical visual assessment and observational triage
          </p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Upload & Analysis Box (Left 7 cols) */}
        <div className="lg:col-span-7 flex flex-col gap-6">
          <Card className="shadow-sm">
            <CardHeader>
              <CardTitle className="text-lg">Image Screening</CardTitle>
              <CardDescription>
                Upload skin lesions, rashes, swelling, or general healthcare images.
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {error && (
                <div className="flex items-center gap-2 rounded-xl bg-destructive/10 p-3 text-xs text-destructive">
                  <AlertCircle className="size-4 shrink-0" />
                  <span>{error}</span>
                </div>
              )}

              {/* Drop / Selector Area */}
              <input
                ref={fileInputRef}
                type="file"
                accept="image/jpeg,image/png,image/webp"
                onChange={handleFileSelect}
                className="hidden"
                id="vision-upload"
              />

              {!previewUrl ? (
                <label
                  htmlFor="vision-upload"
                  className="flex flex-col items-center justify-center rounded-2xl border-2 border-dashed border-border p-8 text-center cursor-pointer transition-colors hover:border-primary/50 hover:bg-muted/40"
                >
                  <div className="flex size-14 items-center justify-center rounded-full bg-primary/10 text-primary">
                    <Upload className="size-6" />
                  </div>
                  <h3 className="mt-3 text-sm font-bold text-foreground">Click to upload image</h3>
                  <p className="mt-1 text-xs text-muted-foreground">JPG, PNG, or WebP up to 5MB</p>
                </label>
              ) : (
                <div className="space-y-4">
                  <div className="relative overflow-hidden rounded-2xl border border-border bg-muted/20 p-2 flex items-center justify-center max-h-72">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={previewUrl}
                      alt="Uploaded preview"
                      className="max-h-64 object-contain rounded-xl"
                    />
                  </div>

                  <div className="space-y-1.5">
                    <label htmlFor="vision-symptoms" className="text-xs font-semibold text-muted-foreground">
                      Symptoms or Context (Optional)
                    </label>
                    <Textarea
                      id="vision-symptoms"
                      placeholder="e.g. Itchy circular rash on arm for 3 days, mild flaking at borders..."
                      value={question}
                      onChange={(e) => setQuestion(e.target.value)}
                      rows={2}
                      className="text-xs resize-none"
                      disabled={analyzing}
                    />
                  </div>

                  <div className="flex items-center justify-between">
                    <span className="text-xs text-muted-foreground truncate max-w-[200px]">
                      {selectedFile?.name}
                    </span>
                    <div className="flex items-center gap-2">
                      <Button variant="outline" size="sm" onClick={handleReset} disabled={analyzing}>
                        Change Image
                      </Button>
                      <Button size="sm" onClick={handleAnalyze} disabled={analyzing}>
                        {analyzing ? <Spinner data-icon="inline-start" /> : <Sparkles data-icon="inline-start" />}
                        {analyzing ? "Analyzing Image..." : "Start Analysis"}
                      </Button>
                    </div>
                  </div>
                </div>
              )}

              <MedicalDisclaimer />
            </CardContent>
          </Card>

          {/* Current Analysis Result */}
          {currentResult && (
            <Card className="border-primary/30 shadow-md animate-rise">
              <CardHeader className="pb-3">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="size-5 text-primary" />
                    <CardTitle className="text-lg">Vision Assessment Report</CardTitle>
                  </div>
                  <RiskBadge level={currentResult.riskLevel} />
                </div>
              </CardHeader>
              <CardContent className="space-y-4 text-sm">
                {currentResult.observation && (
                  <div>
                    <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground">
                      Observations
                    </h4>
                    <p className="mt-1 text-foreground leading-relaxed">{currentResult.observation}</p>
                  </div>
                )}

                {currentResult.possibleConcerns && currentResult.possibleConcerns.length > 0 && (
                  <div>
                    <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground">
                      Possible Concerns
                    </h4>
                    <ul className="mt-1 list-disc list-inside space-y-0.5 text-xs text-foreground/90">
                      {currentResult.possibleConcerns.map((concern, idx) => (
                        <li key={idx}>{concern}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {currentResult.nextStep && (
                  <div className="rounded-xl bg-accent p-3 text-accent-foreground text-xs">
                    <span className="font-bold">Recommended Next Step:</span> {currentResult.nextStep}
                  </div>
                )}

                {currentResult.professionalHelp && (
                  <div className="rounded-xl bg-muted p-3 text-xs text-muted-foreground">
                    <span className="font-semibold text-foreground">Clinical Guidance:</span>{" "}
                    {currentResult.professionalHelp}
                  </div>
                )}
              </CardContent>
            </Card>
          )}
        </div>

        {/* Previous Screenings History (Right 5 cols) */}
        <div className="lg:col-span-5 flex flex-col gap-4">
          <Card className="h-full">
            <CardHeader className="pb-3">
              <CardTitle className="text-base font-bold">Past Vision Screenings</CardTitle>
              <CardDescription>Archive of previous scans and assessments</CardDescription>
            </CardHeader>
            <CardContent>
              {historyLoading ? (
                <div className="space-y-3">
                  <div className="h-20 rounded-xl bg-muted/40 animate-pulse" />
                  <div className="h-20 rounded-xl bg-muted/40 animate-pulse" />
                </div>
              ) : history && history.length > 0 ? (
                <div className="space-y-3 max-h-[550px] overflow-y-auto pr-1">
                  {history.map((item, idx) => (
                    <div
                      key={item.id ?? idx}
                      className="rounded-xl border border-border p-3 text-xs space-y-1.5 transition-colors hover:bg-muted/40"
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-muted-foreground">
                          {item.createdAt ? formatDate(item.createdAt) : "Scanned"}
                        </span>
                        <RiskBadge level={item.riskLevel} />
                      </div>
                      <p className="font-medium text-foreground line-clamp-2">
                        {item.observation || "Visual healthcare assessment"}
                      </p>
                      {item.nextStep && (
                        <p className="text-muted-foreground line-clamp-1">
                          Step: {item.nextStep}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center py-12 text-center">
                  <ImageIcon className="size-10 text-muted-foreground/30" />
                  <p className="mt-2 text-xs font-medium text-muted-foreground">
                    No past image screenings recorded yet.
                  </p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
