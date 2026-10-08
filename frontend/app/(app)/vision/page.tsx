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
  Stethoscope,
  Building2,
  FileText,
  Activity,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Textarea } from "@/components/ui/textarea"
import { Spinner } from "@/components/ui/spinner"
import { Badge } from "@/components/ui/badge"
import { RiskBadge } from "@/components/shared/risk-badge"
import { MedicalDisclaimer } from "@/components/shared/medical-disclaimer"
import { useVisionHistory, SWR_KEYS } from "@/hooks/use-amrit-data"
import { useLanguage } from "@/components/providers/language-provider"
import { analyzeVision, getErrorMessage } from "@/lib/api"
import type { VisionResult } from "@/lib/types"
import { formatDate } from "@/lib/format"
import { cn } from "@/lib/utils"

const DISEASE_PRESETS = [
  { id: "rash", labelEn: "Skin Rash / Allergy", labelHi: "चकत्ते / एलर्जी (Rash)", queryEn: "Acute cutaneous erythematous rash and allergic skin reaction", queryHi: "त्वचा पर लाल चकत्ते और एलर्जी (Rash)" },
  { id: "burn", labelEn: "Burn Mark / Scald", labelHi: "जलने का निशान (Burn Mark)", queryEn: "Thermal burn mark or acute scald injury with peeling skin", queryHi: "जलने का निशान या गर्म वस्तु से त्वचा का जलना (Burn Mark)" },
  { id: "ringworm", labelEn: "Ringworm / Fungal", labelHi: "दाद (Ringworm)", queryEn: "Ringworm circular fungal rash (Tinea Corporis)", queryHi: "दाद और गोल फंगल चकत्ते (Tinea)" },
  { id: "hyperpigmentation", labelEn: "Hyperpigmentation / Melasma", labelHi: "झाइयां / डार्क स्पॉट्स", queryEn: "Hyperpigmentation, melasma, and dark cutaneous patches", queryHi: "झाइयां और त्वचा पर गहरे धब्बे (Hyperpigmentation)" },
  { id: "acne", labelEn: "Acne / Pimples", labelHi: "मुंहासे (Acne)", queryEn: "Acne Vulgaris and pimples on face", queryHi: "मुंहासे और चेहरे पर पिंपल्स" },
  { id: "eczema", labelEn: "Eczema / Dermatitis", labelHi: "एक्जिमा (Eczema)", queryEn: "Atopic Dermatitis and itchy dry eczema flare", queryHi: "एक्जिमा और त्वचा में रूखी खुजली" },
  { id: "psoriasis", labelEn: "Psoriasis", labelHi: "सोरायसिस (Psoriasis)", queryEn: "Plaque Psoriasis with silvery-white scaling", queryHi: "सोरायसिस और चांदी जैसी सफेद पपड़ी" },
  { id: "vitiligo", labelEn: "Vitiligo / White Patches", labelHi: "सफेद दाग (Vitiligo)", queryEn: "Vitiligo depigmented white skin patches", queryHi: "सफेद दाग विटिलिगो (Leukoderma)" },
  { id: "wound", labelEn: "Cut / Open Wound", labelHi: "घाव / कट (Wound)", queryEn: "Cut and superficial open bleeding wound laceration", queryHi: "खुला घाव और त्वचा पर कट (Laceration)" },
  { id: "bruise", labelEn: "Bruise / Hematoma", labelHi: "नील / चोट (Bruise)", queryEn: "Subcutaneous bruise and purple hematoma contusion", queryHi: "चोट का निशान और त्वचा पर नील (Hematoma)" },
  { id: "jaundice", labelEn: "Jaundice / Yellow Eyes", labelHi: "पीलिया (Jaundice)", queryEn: "Jaundice and scleral icterus with yellowing eyes", queryHi: "पीलिया और आंखों में पीलापन (Jaundice)" },
  { id: "pinkeye", labelEn: "Pink Eye / Conjunctivitis", labelHi: "आंख आना (Pink Eye)", queryEn: "Acute conjunctivitis and red inflamed eye", queryHi: "आंख आना और लाल कंजंक्टिवाइटिस" },
  { id: "blisters", labelEn: "Blisters / Shingles", labelHi: "छाले / चेचक (Blisters)", queryEn: "Fluid-filled blisters and shingles / herpes vesicles", queryHi: "पानी भरे छाले और हर्पीस जोस्टर (Shingles)" },
  { id: "hives", labelEn: "Hives / Allergic Rash", labelHi: "पित्ती (Hives / Allergy)", queryEn: "Acute urticaria hives and itchy allergic wheals", queryHi: "पित्ती और एलर्जी के लाल चकत्ते (Hives)" },
  { id: "mole", labelEn: "Dark Mole / Spot", labelHi: "तिल / मस्सा (Mole)", queryEn: "Dark melanocytic mole and spot for melanoma screening", queryHi: "गहरा तिल या मस्सा (Mole Check)" },
  { id: "oral", labelEn: "Oral / Mouth Ulcer", labelHi: "मुंह के छाले (Ulcer)", queryEn: "Aphthous stomatitis and painful mouth canker sore", queryHi: "मुंह के दर्दनाक छाले (Canker Sore)" },
  { id: "nail", labelEn: "Nail Fungus", labelHi: "नाखून फंगल (Nail)", queryEn: "Onychomycosis and thickened fungal toenail / fingernail", queryHi: "नाखूनों का फंगल संक्रमण (Onychomycosis)" },
  { id: "heat", labelEn: "Heat Rash / Miliaria", labelHi: "घमौरियां (Heat Rash)", queryEn: "Prickly heat rash and itchy miliaria rubra", queryHi: "गर्मियों में लाल घमौरियां (Miliaria)" },
  { id: "sprain", labelEn: "Sprain / Joint Swelling", labelHi: "मोच / सूजन (Sprain)", queryEn: "Sprained ankle and acute joint soft tissue swelling", queryHi: "जोड़ों में सूजन और पैर में मोच (Sprain)" },
  { id: "xray", labelEn: "X-Ray / Bone Scan", labelHi: "एक्स-रे (X-Ray)", queryEn: "Radiographic bone X-Ray scan for fracture analysis", queryHi: "हड्डी फ्रैक्चर के लिए एक्स-रे स्कैन" },
  { id: "prescription", labelEn: "Prescription Report", labelHi: "दवा पर्चा (Prescription)", queryEn: "Medical prescription and laboratory report document", queryHi: "डॉक्टर का दवा पर्चा या मेडिकल लैब रिपोर्ट" },
  { id: "clear", labelEn: "Clear / Healthy Skin", labelHi: "सामान्य त्वचा (Clear Skin)", queryEn: "Normal healthy skin screening and clear surface", queryHi: "सामान्य स्वस्थ त्वचा की जांच (Clear Skin)" },
]

export default function VisionPage() {
  const { language, setLanguage } = useLanguage()
  const { data: history, isLoading: historyLoading } = useVisionHistory()
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)
  const [analyzing, setAnalyzing] = useState(false)
  const [currentResult, setCurrentResult] = useState<VisionResult | null>(null)
  const [question, setQuestion] = useState("")
  const [selectedPresetId, setSelectedPresetId] = useState<string | null>(null)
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

  function handleSelectPreset(preset: typeof DISEASE_PRESETS[0]) {
    setSelectedPresetId(preset.id)
    setQuestion(language === "hi" ? preset.queryHi : preset.queryEn)
  }

  async function handleAnalyze() {
    if (!selectedFile || analyzing) return

    setAnalyzing(true)
    setError(null)

    try {
      const res = await analyzeVision(selectedFile, question, language)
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
    setSelectedPresetId(null)
    setError(null)
    if (fileInputRef.current) fileInputRef.current.value = ""
  }

  return (
    <div className="flex flex-col gap-6 pb-12">
      {/* Header with language selector */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b pb-4">
        <div className="flex items-center gap-3">
          <div className="flex size-11 items-center justify-center rounded-2xl bg-warning/15 text-warning">
            <ScanSearch className="size-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold tracking-tight">AI Vision Analysis</h1>
            <p className="text-xs sm:text-sm text-muted-foreground">
              {language === "hi"
                ? "त्वचा रोग, चकत्ते, चोट और विशिष्ट बीमारियों की नैदानिक छवि जांच"
                : "Multimodal clinical image screening, dermatological triage & disease assessment"}
            </p>
          </div>
        </div>

        {/* Language toggle: English & Hindi */}
        <div className="flex items-center rounded-lg border border-border bg-card p-1 text-xs">
          <button
            type="button"
            onClick={() => {
              setLanguage("en")
              if (selectedPresetId) {
                const found = DISEASE_PRESETS.find((p) => p.id === selectedPresetId)
                if (found) setQuestion(found.queryEn)
              }
            }}
            className={cn(
              "rounded px-2.5 py-1 font-medium transition-colors",
              language === "en" ? "bg-primary text-primary-foreground shadow-sm" : "text-muted-foreground hover:text-foreground"
            )}
            title="Switch to English"
          >
            English
          </button>
          <button
            type="button"
            onClick={() => {
              setLanguage("hi")
              if (selectedPresetId) {
                const found = DISEASE_PRESETS.find((p) => p.id === selectedPresetId)
                if (found) setQuestion(found.queryHi)
              }
            }}
            className={cn(
              "rounded px-2.5 py-1 font-medium transition-colors",
              language === "hi" ? "bg-primary text-primary-foreground shadow-sm" : "text-muted-foreground hover:text-foreground"
            )}
            title="हिंदी में बदलें"
          >
            हिंदी (Hindi)
          </button>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Upload & Analysis Box (Left 7 cols) */}
        <div className="lg:col-span-7 flex flex-col gap-6">
          <Card className="shadow-sm">
            <CardHeader className="pb-3">
              <CardTitle className="text-lg">
                {language === "hi" ? "छवि स्क्रीनिंग और रोग चयन" : "Clinical Image Screening & Disease Triage"}
              </CardTitle>
              <CardDescription>
                {language === "hi"
                  ? "त्वचा के दाने, चकत्ते, घाव, मोच या किसी भी बीमारी की फोटो अपलोड करें और नीचे दिए गए विकल्पों में से चुनें।"
                  : "Upload photos of rashes, burns, wounds, eye redness, or select a disease condition below for specific triage."}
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
                  <h3 className="mt-3 text-sm font-bold text-foreground">
                    {language === "hi" ? "छवि अपलोड करने के लिए क्लिक करें" : "Click to upload medical image"}
                  </h3>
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

                  {/* Disease / Condition Quick Selector Chips */}
                  <div className="space-y-2">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-semibold text-foreground">
                        {language === "hi" ? "विशिष्ट बीमारी चुनें (Select Particular Disease):" : "Select Particular Disease for Tailored Reply:"}
                      </span>
                      {selectedPresetId && (
                        <button
                          type="button"
                          onClick={() => {
                            setSelectedPresetId(null)
                            setQuestion("")
                          }}
                          className="text-[11px] text-muted-foreground hover:text-foreground underline"
                        >
                          {language === "hi" ? "चयन हटाएं" : "Clear selection"}
                        </button>
                      )}
                    </div>
                    <div className="flex flex-wrap gap-1.5 max-h-36 overflow-y-auto p-1 rounded-xl border border-border/60 bg-muted/30">
                      {DISEASE_PRESETS.map((preset) => {
                        const isSelected = selectedPresetId === preset.id
                        return (
                          <button
                            key={preset.id}
                            type="button"
                            onClick={() => handleSelectPreset(preset)}
                            className={cn(
                              "rounded-full px-2.5 py-1 text-[11px] font-medium transition-all cursor-pointer border",
                              isSelected
                                ? "bg-primary text-primary-foreground border-primary shadow-sm"
                                : "bg-card text-foreground border-border hover:border-primary/50 hover:bg-muted"
                            )}
                          >
                            {language === "hi" ? preset.labelHi : preset.labelEn}
                          </button>
                        )
                      })}
                    </div>
                  </div>

                  {/* Symptom Context Textarea */}
                  <div className="space-y-1.5">
                    <label htmlFor="vision-symptoms" className="text-xs font-semibold text-muted-foreground">
                      {language === "hi"
                        ? "लक्षण या बीमारी का नाम (Symptoms / Particular Disease Name):"
                        : "Symptom Context or Disease Name (Custom Input or Selected Above):"}
                    </label>
                    <Textarea
                      id="vision-symptoms"
                      placeholder={
                        language === "hi"
                          ? "उदा. हाथ पर गोल खुजली वाला दाद (Ringworm), 3 दिन से लाली और पपड़ी..."
                          : "e.g. Itchy circular rash on arm for 3 days, mild flaking at borders (Ringworm)..."
                      }
                      value={question}
                      onChange={(e) => {
                        setQuestion(e.target.value)
                        setSelectedPresetId(null)
                      }}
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
                        {language === "hi" ? "छवि बदलें" : "Change Image"}
                      </Button>
                      <Button size="sm" onClick={handleAnalyze} disabled={analyzing} className="gap-1.5">
                        {analyzing ? <Spinner className="size-4" /> : <Sparkles className="size-4" />}
                        {analyzing
                          ? (language === "hi" ? "विश्लेषण किया जा रहा है..." : "Analyzing Image...")
                          : (language === "hi" ? "विश्लेषण शुरू करें" : "Start Analysis")}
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
                    <CardTitle className="text-lg">
                      {language === "hi" ? "नैदानिक छवि मूल्यांकन रिपोर्ट" : "Vision Assessment Report"}
                    </CardTitle>
                  </div>
                  <RiskBadge level={currentResult.riskLevel} />
                </div>
              </CardHeader>
              <CardContent className="space-y-4 text-sm">
                {/* Clinical Observations */}
                {currentResult.observation && (
                  <div>
                    <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground">
                      {language === "hi" ? "दृश्य अवलोकन (Observations):" : "Observations:"}
                    </h4>
                    <p className="mt-1 text-foreground leading-relaxed text-xs sm:text-sm">
                      {currentResult.observation}
                    </p>
                  </div>
                )}

                {/* Possible Concerns / Differential Considerations */}
                {currentResult.possibleConcerns && currentResult.possibleConcerns.length > 0 && (
                  <div>
                    <h4 className="text-xs font-bold uppercase tracking-wider text-muted-foreground mb-1.5">
                      {language === "hi"
                        ? "संभावित नैदानिक विचार (Possible Concerns):"
                        : "Possible Concerns (Differential Considerations):"}
                    </h4>
                    <ul className="list-disc list-inside space-y-1 text-xs text-foreground/90 pl-1">
                      {currentResult.possibleConcerns.map((concern, idx) => (
                        <li key={idx} className="leading-relaxed">
                          {concern}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Recommended Next Step & Specialist Guidance */}
                {currentResult.nextStep && (
                  <div className="rounded-xl border border-primary/25 bg-primary/5 p-3.5 text-xs space-y-1.5">
                    <div className="flex items-center gap-1.5 font-bold text-primary">
                      <Stethoscope className="size-4 shrink-0" />
                      <span>
                        {language === "hi"
                          ? "अनुशंसित अगला कदम व विशेषज्ञ परामर्श (Recommended Next Step):"
                          : "Recommended Next Step & Clinical Referral:"}
                      </span>
                    </div>
                    <p className="text-foreground leading-relaxed pl-5">
                      {currentResult.nextStep}
                    </p>
                  </div>
                )}

                {currentResult.professionalHelp && (
                  <div className="rounded-xl bg-muted/60 p-3 text-xs text-muted-foreground">
                    <span className="font-semibold text-foreground">
                      {language === "hi" ? "व्यावसायिक नैदानिक सलाह:" : "Clinical Guidance:"}{" "}
                    </span>
                    {currentResult.professionalHelp}
                  </div>
                )}

                {currentResult.disclaimer && (
                  <p className="text-[11px] text-muted-foreground/80 italic border-t pt-2">
                    {currentResult.disclaimer}
                  </p>
                )}
              </CardContent>
            </Card>
          )}
        </div>

        {/* Previous Screenings History (Right 5 cols) */}
        <div className="lg:col-span-5 flex flex-col gap-4">
          <Card className="h-full">
            <CardHeader className="pb-3">
              <CardTitle className="text-base font-bold">
                {language === "hi" ? "पिछले स्कैन और स्क्रीनिंग" : "Past Vision Screenings"}
              </CardTitle>
              <CardDescription>
                {language === "hi" ? "पूर्व छवि विश्लेषण का संग्रह" : "Archive of previous scans and assessments"}
              </CardDescription>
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
                        <span className="text-muted-foreground text-[11px]">
                          {item.createdAt ? formatDate(item.createdAt) : "Scanned"}
                        </span>
                        <RiskBadge level={item.riskLevel} />
                      </div>
                      <p className="font-medium text-foreground line-clamp-2">
                        {item.observation || "Visual healthcare assessment"}
                      </p>
                      {item.nextStep && (
                        <p className="text-muted-foreground line-clamp-2 text-[11px]">
                          {item.nextStep}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center py-12 text-center">
                  <ImageIcon className="size-10 text-muted-foreground/30" />
                  <p className="mt-2 text-xs font-medium text-muted-foreground">
                    {language === "hi" ? "कोई पिछला स्कैन उपलब्ध नहीं है।" : "No past image screenings recorded yet."}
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
