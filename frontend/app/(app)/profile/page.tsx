"use client"

import * as React from "react"
import Link from "next/link"
import {
  UserRound,
  Mail,
  ShieldCheck,
  LogOut,
  MapPin,
  Globe,
  FileHeart,
  Syringe,
  Pencil,
  Sparkles,
  Copy,
  Check,
  CheckCircle2,
  AlertCircle,
  Activity,
  QrCode,
  Droplets,
  HeartPulse,
  Flame,
  ArrowRight,
  Fingerprint,
  Stethoscope,
  PhoneCall,
  Loader2,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { Badge } from "@/components/ui/badge"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { Input } from "@/components/ui/input"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import {
  useCurrentUser,
  useHealthRecords,
  useVaccinations,
} from "@/hooks/use-amrit-data"
import { updateCurrentUser } from "@/lib/api"
import { logout } from "@/lib/auth"
import { getDisplayName, getInitials } from "@/lib/format"
import { toast } from "sonner"

const GENDER_OPTIONS = [
  { value: "Male", label: "Male", icon: "👨" },
  { value: "Female", label: "Female", icon: "👩" },
  { value: "Non-Binary / Other", label: "Non-Binary / Other", icon: "⚧" },
  { value: "Prefer not to say", label: "Prefer not to say", icon: "🔒" },
]

const QUICK_AGE_PRESETS = [18, 22, 28, 35, 45, 60]

const QUICK_LOCATION_PRESETS = [
  "Mumbai, Maharashtra",
  "Delhi, NCR",
  "Bengaluru, Karnataka",
  "Ahmedabad, Gujarat",
  "Hyderabad, Telangana",
  "Pune, Maharashtra",
  "Chennai, Tamil Nadu",
  "Kolkata, West Bengal",
]

export default function ProfilePage() {
  const { data: user, isLoading: userLoading, mutate: mutateUser } = useCurrentUser()
  const { data: records } = useHealthRecords()
  const { data: vaccines } = useVaccinations()

  const displayName = getDisplayName(user)
  const initials = getInitials(user)
  const latestRecord = records && records.length > 0 ? records[0] : null
  const bloodGroup = latestRecord?.bloodGroup || null

  // Edit Profile Dialog State
  const [isEditDialogOpen, setIsEditDialogOpen] = React.useState(false)
  const [formData, setFormData] = React.useState({
    name: "",
    age: "",
    gender: "",
    location: "",
    language: "English",
  })
  const [isSubmitting, setIsSubmitting] = React.useState(false)
  const [errorMessage, setErrorMessage] = React.useState<string | null>(null)
  const [hasCopiedId, setHasCopiedId] = React.useState(false)

  // Populate form when opening dialog or when user data changes
  React.useEffect(() => {
    if (user) {
      setFormData({
        name: user.name || user.full_name || "",
        age: user.age ? String(user.age) : "",
        gender: user.gender || "",
        location: user.location || "",
        language: user.language || "English",
      })
    }
  }, [user])

  const handleOpenEdit = () => {
    if (user) {
      setFormData({
        name: user.name || user.full_name || "",
        age: user.age ? String(user.age) : "",
        gender: user.gender || "",
        location: user.location || "",
        language: user.language || "English",
      })
    }
    setErrorMessage(null)
    setIsEditDialogOpen(true)
  }

  const handleCopyId = () => {
    const healthId = `AMR-${String(user?.id ?? 1).padStart(6, "0")}`
    navigator.clipboard?.writeText(healthId)
    setHasCopiedId(true)
    toast.success("Health ID copied to clipboard!", {
      description: healthId,
    })
    setTimeout(() => setHasCopiedId(false), 2000)
  }

  const handleSubmitProfile = async (e: React.FormEvent) => {
    e.preventDefault()
    setErrorMessage(null)

    let parsedAge: number | null = null
    if (formData.age.trim() !== "") {
      parsedAge = parseInt(formData.age, 10)
      if (isNaN(parsedAge) || parsedAge < 1 || parsedAge > 125) {
        setErrorMessage("Please enter a valid age between 1 and 125.")
        return
      }
    }

    setIsSubmitting(true)
    try {
      const updated = await updateCurrentUser({
        name: formData.name.trim() || undefined,
        age: parsedAge,
        gender: formData.gender.trim() || undefined,
        location: formData.location.trim() || undefined,
        language: formData.language.trim() || undefined,
      })

      await mutateUser(updated, { revalidate: true })
      toast.success("Profile updated successfully!", {
        description: "Your health demographics and identity have been saved.",
      })
      setIsEditDialogOpen(false)
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Failed to update profile."
      setErrorMessage(msg)
      toast.error(msg)
    } finally {
      setIsSubmitting(false)
    }
  }

  // Profile completion calculation
  const hasAge = Boolean(user?.age)
  const hasGender = Boolean(user?.gender && user.gender !== "Not specified")
  const hasLocation = Boolean(user?.location && user.location !== "Registered Patient")

  const completionFields = [hasAge, hasGender, hasLocation]
  const completedCount = completionFields.filter(Boolean).length
  const profileCompletePercent = Math.round(((1 + completedCount) / 4) * 100) // 1 for account itself

  // Demographic age stage helper
  const getAgeStage = (age?: number | null) => {
    if (!age) return null
    if (age < 18) return { stage: "Adolescent / Pediatric", advice: "Growth monitoring, immunizations, and annual physical checkups." }
    if (age <= 35) return { stage: "Young Adult", advice: "Cardiovascular baseline, mental wellness, routine dental & metabolic screenings." }
    if (age <= 55) return { stage: "Adult", advice: "Annual lipid & glucose panels, blood pressure monitoring, and cardiovascular fitness." }
    return { stage: "Senior Adult", advice: "Comprehensive cardiac screening, bone density (DEXA), and vision checks." }
  }

  const ageStageInfo = getAgeStage(user?.age)

  return (
    <div className="flex flex-col gap-6 max-w-4xl pb-12">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="flex size-11 items-center justify-center rounded-2xl bg-primary/10 text-primary ring-2 ring-primary/20">
            <UserRound className="size-6" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-2xl font-bold tracking-tight">Patient Profile</h1>
              <Badge variant="outline" className="border-primary/30 text-primary text-[10px] uppercase font-bold tracking-wider">
                Digital ID
              </Badge>
            </div>
            <p className="text-sm text-muted-foreground">
              Account identity, demographic health parameters, and localized emergency routing
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <Button onClick={handleOpenEdit} className="gap-2 shadow-sm">
            <Pencil className="size-4" />
            Edit Profile
          </Button>
          <Button
            variant="outline"
            onClick={() => logout()}
            className="text-destructive hover:bg-destructive/10 gap-2 border-destructive/20"
          >
            <LogOut className="size-4" />
            Sign Out
          </Button>
        </div>
      </div>

      {/* Completion Banner (shows when age, gender, or location is missing) */}
      {(!hasAge || !hasGender || !hasLocation) && !userLoading && (
        <Card className="border-amber-500/30 bg-gradient-to-r from-amber-500/10 via-amber-500/5 to-transparent shadow-sm">
          <CardContent className="p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-start gap-3">
              <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-amber-500/20 text-amber-500 mt-0.5">
                <Sparkles className="size-5" />
              </div>
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <h3 className="text-sm font-semibold text-foreground">
                    Complete Your Health Demographics ({profileCompletePercent}% finished)
                  </h3>
                  <Badge variant="secondary" className="text-[10px] bg-amber-500/20 text-amber-400">
                    Recommended
                  </Badge>
                </div>
                <p className="text-xs text-muted-foreground leading-relaxed">
                  Specify your <strong>Age</strong>, <strong>Gender</strong>, and <strong>Location</strong> so AMRIT can calibrate AI symptom analysis, life-stage vaccine schedules, and regional emergency routing.
                </p>
                <div className="flex flex-wrap gap-2 pt-1 text-[11px]">
                  {!hasAge && <span className="rounded-md bg-amber-500/15 px-2 py-0.5 text-amber-300 font-medium">• Missing Age</span>}
                  {!hasGender && <span className="rounded-md bg-amber-500/15 px-2 py-0.5 text-amber-300 font-medium">• Missing Gender</span>}
                  {!hasLocation && <span className="rounded-md bg-amber-500/15 px-2 py-0.5 text-amber-300 font-medium">• Missing Location</span>}
                </div>
              </div>
            </div>
            <Button
              onClick={handleOpenEdit}
              size="sm"
              className="shrink-0 bg-amber-600 hover:bg-amber-500 text-white gap-1.5 self-start sm:self-center shadow-sm"
            >
              Specify Now
              <ArrowRight className="size-3.5" />
            </Button>
          </CardContent>
        </Card>
      )}

      {/* DIGITAL AMRIT SMART HEALTH CARD (Visual Hero) */}
      <div className="relative overflow-hidden rounded-2xl border border-primary/30 bg-gradient-to-br from-emerald-950/60 via-card to-zinc-900/80 p-6 shadow-xl backdrop-blur-md">
        {/* Ambient background glow accents */}
        <div className="pointer-events-none absolute -right-16 -top-16 size-64 rounded-full bg-primary/10 blur-3xl" />
        <div className="pointer-events-none absolute -left-12 -bottom-12 size-48 rounded-full bg-teal-500/10 blur-2xl" />

        {/* Card Header Strip */}
        <div className="relative flex flex-wrap items-center justify-between gap-3 border-b border-white/10 pb-4">
          <div className="flex items-center gap-2.5">
            <div className="flex size-8 items-center justify-center rounded-lg bg-primary text-primary-foreground shadow-sm">
              <Stethoscope className="size-4" />
            </div>
            <div>
              <p className="text-xs font-black tracking-widest text-primary uppercase">AMRIT HEALTH CARD</p>
              <p className="text-[10px] text-muted-foreground tracking-wider uppercase">Unified Health Record ID</p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <Badge variant="outline" className="border-emerald-500/30 bg-emerald-500/10 text-emerald-400 text-[10px] tracking-wide gap-1 font-mono">
              <QrCode className="size-3" />
              ABDM READY
            </Badge>
            <div className="flex items-center gap-1.5 rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-[11px] font-medium text-emerald-400 border border-emerald-500/20">
              <span className="relative flex size-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full size-2 bg-emerald-500"></span>
              </span>
              Verified Active
            </div>
          </div>
        </div>

        {/* Card Main Body */}
        <div className="relative mt-5 flex flex-col md:flex-row md:items-center md:justify-between gap-6">
          <div className="flex items-center gap-4">
            <Avatar className="size-20 border-2 border-primary/40 shadow-lg">
              <AvatarFallback className="bg-gradient-to-br from-primary/30 to-primary/10 text-2xl font-bold text-primary">
                {initials}
              </AvatarFallback>
            </Avatar>
            <div className="space-y-1">
              <h2 className="text-2xl font-bold tracking-tight text-foreground">
                {userLoading ? <Skeleton className="h-7 w-48" /> : displayName || "Patient"}
              </h2>
              <div className="flex items-center gap-2 text-xs text-muted-foreground">
                <Mail className="size-3.5 text-primary/70" />
                <span>{userLoading ? <Skeleton className="h-4 w-36" /> : user?.email || "No email"}</span>
              </div>
              <div className="flex items-center gap-2 pt-0.5">
                <span className="font-mono text-xs font-semibold text-primary bg-primary/15 px-2 py-0.5 rounded-md border border-primary/20">
                  AMR-{String(user?.id ?? 1).padStart(6, "0")}
                </span>
                <button
                  type="button"
                  onClick={handleCopyId}
                  className="inline-flex items-center gap-1 text-[11px] text-muted-foreground hover:text-foreground transition-colors"
                  title="Copy Health ID"
                >
                  {hasCopiedId ? <Check className="size-3 text-emerald-400" /> : <Copy className="size-3" />}
                  <span>{hasCopiedId ? "Copied" : "Copy"}</span>
                </button>
              </div>
            </div>
          </div>

          {/* Quick Edit shortcut on the card */}
          <div className="flex items-center gap-3">
            <Button
              variant="secondary"
              size="sm"
              onClick={handleOpenEdit}
              className="gap-2 bg-white/5 hover:bg-white/10 border border-white/10 text-foreground"
            >
              <Pencil className="size-3.5" />
              Update Details
            </Button>
          </div>
        </div>

        {/* Card Demographics Matrix */}
        <div className="relative mt-6 grid grid-cols-2 sm:grid-cols-4 gap-3 pt-5 border-t border-white/10">
          {/* Age Box */}
          <div
            onClick={handleOpenEdit}
            className="group cursor-pointer rounded-xl bg-card/60 hover:bg-primary/5 p-3.5 border border-white/5 hover:border-primary/30 transition-all"
          >
            <div className="flex items-center justify-between text-muted-foreground">
              <span className="text-[11px] font-semibold uppercase tracking-wider">Age</span>
              <Activity className="size-3.5 text-primary group-hover:scale-110 transition-transform" />
            </div>
            <div className="mt-2">
              {user?.age ? (
                <div>
                  <p className="text-base font-bold text-foreground">
                    {user.age} <span className="text-xs font-normal text-muted-foreground">yrs</span>
                  </p>
                  <p className="text-[10px] text-primary font-medium truncate mt-0.5">
                    {ageStageInfo?.stage || "Patient"}
                  </p>
                </div>
              ) : (
                <div className="flex items-center gap-1 text-xs text-amber-400 font-medium mt-1">
                  <span>+ Specify Age</span>
                </div>
              )}
            </div>
          </div>

          {/* Gender Box */}
          <div
            onClick={handleOpenEdit}
            className="group cursor-pointer rounded-xl bg-card/60 hover:bg-primary/5 p-3.5 border border-white/5 hover:border-primary/30 transition-all"
          >
            <div className="flex items-center justify-between text-muted-foreground">
              <span className="text-[11px] font-semibold uppercase tracking-wider">Gender</span>
              <Fingerprint className="size-3.5 text-teal group-hover:scale-110 transition-transform" />
            </div>
            <div className="mt-2">
              {user?.gender && user.gender !== "Not specified" ? (
                <div>
                  <p className="text-base font-bold text-foreground truncate">
                    {user.gender}
                  </p>
                  <p className="text-[10px] text-teal font-medium mt-0.5">Specified</p>
                </div>
              ) : (
                <div className="flex items-center gap-1 text-xs text-amber-400 font-medium mt-1">
                  <span>+ Specify Gender</span>
                </div>
              )}
            </div>
          </div>

          {/* Location Box */}
          <div
            onClick={handleOpenEdit}
            className="group cursor-pointer rounded-xl bg-card/60 hover:bg-primary/5 p-3.5 border border-white/5 hover:border-primary/30 transition-all"
          >
            <div className="flex items-center justify-between text-muted-foreground">
              <span className="text-[11px] font-semibold uppercase tracking-wider">Location</span>
              <MapPin className="size-3.5 text-emerald-400 group-hover:scale-110 transition-transform" />
            </div>
            <div className="mt-2">
              {user?.location && user.location !== "Registered Patient" ? (
                <div>
                  <p className="text-sm font-bold text-foreground truncate" title={user.location}>
                    {user.location}
                  </p>
                  <p className="text-[10px] text-emerald-400 font-medium mt-0.5">Emergency Grid Connected</p>
                </div>
              ) : (
                <div className="flex items-center gap-1 text-xs text-amber-400 font-medium mt-1">
                  <span>+ Specify Location</span>
                </div>
              )}
            </div>
          </div>

          {/* Language Box */}
          <div
            onClick={handleOpenEdit}
            className="group cursor-pointer rounded-xl bg-card/60 hover:bg-primary/5 p-3.5 border border-white/5 hover:border-primary/30 transition-all"
          >
            <div className="flex items-center justify-between text-muted-foreground">
              <span className="text-[11px] font-semibold uppercase tracking-wider">Language</span>
              <Globe className="size-3.5 text-sky-400 group-hover:scale-110 transition-transform" />
            </div>
            <div className="mt-2">
              <p className="text-sm font-bold text-foreground truncate">
                {user?.language || "English"}
              </p>
              <p className="text-[10px] text-sky-400 font-medium mt-0.5">AI Voice & Text</p>
            </div>
          </div>
        </div>
      </div>

      {/* HEALTH DEMOGRAPHICS & PERSONALIZED WELLNESS INTELLIGENCE */}
      <div className="grid gap-6 md:grid-cols-2">
        {/* Demographic Wellness Card */}
        <Card className="shadow-sm border-primary/20">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <HeartPulse className="size-4 text-primary" />
                <CardTitle className="text-base font-semibold">Personalized Health Snapshot</CardTitle>
              </div>
              {hasAge && (
                <Badge variant="secondary" className="text-[11px] font-medium">
                  {user?.age} yrs • {user?.gender || "Patient"}
                </Badge>
              )}
            </div>
            <CardDescription className="text-xs">
              Demographic-specific wellness metrics and preventive health guidelines
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4 pt-1">
            {hasAge ? (
              <>
                <div className="rounded-xl bg-primary/10 border border-primary/20 p-3.5">
                  <div className="flex items-center gap-2 text-xs font-semibold text-primary">
                    <Sparkles className="size-3.5" />
                    <span>Preventive Care Focus ({ageStageInfo?.stage})</span>
                  </div>
                  <p className="mt-1 text-xs text-foreground/90 leading-relaxed">
                    {ageStageInfo?.advice}
                  </p>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div className="rounded-xl bg-muted/40 p-3 border border-border/50">
                    <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
                      <Droplets className="size-3.5 text-sky-400" />
                      <span>Target Hydration</span>
                    </div>
                    <p className="mt-1 text-sm font-bold text-foreground">
                      {user?.gender === "Female" ? "2.3 – 2.7 Liters" : "2.8 – 3.2 Liters"}
                    </p>
                    <p className="text-[10px] text-muted-foreground">Daily baseline</p>
                  </div>

                  <div className="rounded-xl bg-muted/40 p-3 border border-border/50">
                    <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
                      <Flame className="size-3.5 text-amber-400" />
                      <span>Activity Target</span>
                    </div>
                    <p className="mt-1 text-sm font-bold text-foreground">150 min / week</p>
                    <p className="text-[10px] text-muted-foreground">Moderate cardio</p>
                  </div>
                </div>
              </>
            ) : (
              <div className="flex flex-col items-center justify-center p-6 text-center rounded-xl bg-muted/20 border border-dashed border-border/60">
                <Activity className="size-8 text-muted-foreground/60 mb-2" />
                <p className="text-xs font-semibold text-foreground">Age Not Yet Specified</p>
                <p className="text-xs text-muted-foreground mt-1 max-w-xs">
                  Provide your age to unlock tailored preventive screening advice and vital targets.
                </p>
                <Button variant="outline" size="sm" onClick={handleOpenEdit} className="mt-3 text-xs">
                  Set Age & Gender
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Regional Emergency & Care Zone Card */}
        <Card className="shadow-sm border-primary/20">
          <CardHeader className="pb-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <MapPin className="size-4 text-emerald-400" />
                <CardTitle className="text-base font-semibold">Location & Care Grid</CardTitle>
              </div>
              <Badge variant="outline" className="text-[11px] border-emerald-500/30 text-emerald-400">
                24/7 Triage
              </Badge>
            </div>
            <CardDescription className="text-xs">
              Geographic routing for emergency services and localized clinical triage
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4 pt-1">
            <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/20 p-3.5">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2 text-xs font-semibold text-emerald-400">
                  <MapPin className="size-3.5" />
                  <span>
                    {hasLocation ? user?.location : "National Health Grid (No city set)"}
                  </span>
                </div>
                {hasLocation ? (
                  <Badge variant="secondary" className="text-[10px] bg-emerald-500/20 text-emerald-400">
                    Active
                  </Badge>
                ) : (
                  <Button variant="ghost" size="xs" onClick={handleOpenEdit} className="text-xs text-emerald-400 underline p-0 h-auto">
                    Set City
                  </Button>
                )}
              </div>
              <p className="mt-1 text-xs text-muted-foreground leading-relaxed">
                {hasLocation
                  ? `AMRIT routes emergency alerts and hospital dispatch nearest to ${user?.location}.`
                  : "Specify your city to enable fast 1-tap localized hospital dispatch and ambulance routing."}
              </p>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="rounded-xl bg-muted/40 p-3 border border-border/50">
                <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
                  <PhoneCall className="size-3.5 text-destructive" />
                  <span>National Ambulance</span>
                </div>
                <p className="mt-1 text-lg font-black text-destructive tracking-tight">108</p>
                <p className="text-[10px] text-muted-foreground">Toll-free emergency</p>
              </div>

              <div className="rounded-xl bg-muted/40 p-3 border border-border/50">
                <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
                  <ShieldCheck className="size-3.5 text-primary" />
                  <span>Emergency SOS</span>
                </div>
                <p className="mt-1 text-lg font-black text-primary tracking-tight">112</p>
                <p className="text-[10px] text-muted-foreground">Unified all-India helpline</p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Clinical Summary Cards */}
      <div className="grid gap-4 sm:grid-cols-3">
        <Link href="/health-records" className="group">
          <Card className="p-4 transition-all hover:border-primary/40 hover:shadow-md h-full">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="flex size-10 items-center justify-center rounded-xl bg-primary/10 text-primary group-hover:scale-105 transition-transform">
                  <FileHeart className="size-5" />
                </div>
                <div>
                  <p className="text-xs font-semibold text-muted-foreground">Clinical Records</p>
                  <p className="text-xl font-bold">{records?.length ?? 0} Recorded</p>
                </div>
              </div>
              <ArrowRight className="size-4 text-muted-foreground group-hover:text-primary group-hover:translate-x-0.5 transition-all" />
            </div>
            {bloodGroup && (
              <div className="mt-3 pt-2 border-t border-border/40 text-[11px] text-muted-foreground flex items-center justify-between">
                <span>Blood Group:</span>
                <span className="font-bold text-foreground">{bloodGroup}</span>
              </div>
            )}
          </Card>
        </Link>

        <Link href="/vaccinations" className="group">
          <Card className="p-4 transition-all hover:border-teal/40 hover:shadow-md h-full">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="flex size-10 items-center justify-center rounded-xl bg-teal/15 text-teal group-hover:scale-105 transition-transform">
                  <Syringe className="size-5" />
                </div>
                <div>
                  <p className="text-xs font-semibold text-muted-foreground">Vaccinations</p>
                  <p className="text-xl font-bold">{vaccines?.length ?? 0} Administered</p>
                </div>
              </div>
              <ArrowRight className="size-4 text-muted-foreground group-hover:text-teal group-hover:translate-x-0.5 transition-all" />
            </div>
            <div className="mt-3 pt-2 border-t border-border/40 text-[11px] text-muted-foreground flex items-center justify-between">
              <span>Immunization Passport:</span>
              <span className="font-bold text-teal">Synchronized</span>
            </div>
          </Card>
        </Link>

        <Card className="p-4 h-full">
          <div className="flex items-center gap-3">
            <div className="flex size-10 items-center justify-center rounded-xl bg-primary/10 text-primary">
              <ShieldCheck className="size-5" />
            </div>
            <div>
              <p className="text-xs font-semibold text-muted-foreground">Data Privacy</p>
              <p className="text-sm font-bold text-primary">Encrypted Local SQLite</p>
            </div>
          </div>
          <div className="mt-3 pt-2 border-t border-border/40 text-[11px] text-muted-foreground flex items-center justify-between">
            <span>HIPAA & ABDM Security:</span>
            <span className="font-bold text-emerald-400">100% On-Device</span>
          </div>
        </Card>
      </div>

      {/* EDIT PROFILE DIALOG */}
      <Dialog open={isEditDialogOpen} onOpenChange={setIsEditDialogOpen}>
        <DialogContent className="sm:max-w-lg">
          <DialogHeader>
            <div className="flex items-center gap-2 text-primary mb-1">
              <UserRound className="size-5" />
              <DialogTitle className="text-lg font-bold">Edit Patient Profile</DialogTitle>
            </div>
            <DialogDescription className="text-xs text-muted-foreground">
              Specify your age, gender, and home location to enable personalized medical insights and local emergency response.
            </DialogDescription>
          </DialogHeader>

          {errorMessage && (
            <div className="flex items-center gap-2 rounded-xl bg-destructive/10 p-3 text-xs text-destructive">
              <AlertCircle className="size-4 shrink-0" />
              <span>{errorMessage}</span>
            </div>
          )}

          <form onSubmit={handleSubmitProfile} className="space-y-4 py-2">
            {/* Full Name */}
            <div className="space-y-1.5">
              <label htmlFor="name-input" className="text-xs font-semibold text-foreground">
                Full Name
              </label>
              <Input
                id="name-input"
                placeholder="e.g. Hansil Patel"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                className="h-9"
              />
            </div>

            {/* Age & Quick Presets */}
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label htmlFor="age-input" className="text-xs font-semibold text-foreground">
                  Age (in years) <span className="text-primary">*</span>
                </label>
                <span className="text-[11px] text-muted-foreground">Quick presets:</span>
              </div>
              <div className="flex items-center gap-2">
                <Input
                  id="age-input"
                  type="number"
                  min="1"
                  max="125"
                  placeholder="e.g. 24"
                  value={formData.age}
                  onChange={(e) => setFormData({ ...formData, age: e.target.value })}
                  className="h-9 max-w-[120px]"
                />
                <div className="flex flex-wrap gap-1">
                  {QUICK_AGE_PRESETS.map((val) => (
                    <button
                      key={val}
                      type="button"
                      onClick={() => setFormData({ ...formData, age: String(val) })}
                      className={`px-2 py-1 text-xs rounded-md border transition-all ${
                        formData.age === String(val)
                          ? "bg-primary text-primary-foreground border-primary font-bold"
                          : "bg-muted/40 hover:bg-muted text-muted-foreground border-border/50"
                      }`}
                    >
                      {val}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Gender Selection */}
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-foreground">
                Gender <span className="text-primary">*</span>
              </label>
              <div className="grid grid-cols-2 gap-2">
                {GENDER_OPTIONS.map((opt) => {
                  const isSelected = formData.gender.toLowerCase() === opt.value.toLowerCase()
                  return (
                    <button
                      key={opt.value}
                      type="button"
                      onClick={() => setFormData({ ...formData, gender: opt.value })}
                      className={`flex items-center gap-2 p-2.5 rounded-xl border text-xs font-medium text-left transition-all ${
                        isSelected
                          ? "bg-primary/15 border-primary text-primary font-bold shadow-xs"
                          : "bg-card hover:bg-muted/40 border-border/60 text-muted-foreground"
                      }`}
                    >
                      <span className="text-base">{opt.icon}</span>
                      <span className="truncate">{opt.label}</span>
                    </button>
                  )
                })}
              </div>
            </div>

            {/* Location & Quick Metro Chips */}
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label htmlFor="location-input" className="text-xs font-semibold text-foreground">
                  Location / City <span className="text-primary">*</span>
                </label>
                <span className="text-[11px] text-muted-foreground">Major cities:</span>
              </div>
              <Input
                id="location-input"
                placeholder="e.g. Mumbai, Maharashtra or London, UK"
                value={formData.location}
                onChange={(e) => setFormData({ ...formData, location: e.target.value })}
                className="h-9"
              />
              <div className="flex flex-wrap gap-1 pt-1">
                {QUICK_LOCATION_PRESETS.slice(0, 5).map((loc) => (
                  <button
                    key={loc}
                    type="button"
                    onClick={() => setFormData({ ...formData, location: loc })}
                    className={`px-2 py-0.5 text-[11px] rounded-md border transition-all ${
                      formData.location === loc
                        ? "bg-emerald-500/20 text-emerald-300 border-emerald-500/50 font-bold"
                        : "bg-muted/30 hover:bg-muted text-muted-foreground border-border/40"
                    }`}
                  >
                    {loc.split(",")[0]}
                  </button>
                ))}
              </div>
            </div>

            {/* Preferred Language */}
            <div className="space-y-1.5">
              <label htmlFor="language-input" className="text-xs font-semibold text-foreground">
                Preferred Language
              </label>
              <select
                id="language-input"
                value={formData.language}
                onChange={(e) => setFormData({ ...formData, language: e.target.value })}
                className="h-9 w-full rounded-lg border border-input bg-background px-3 py-1 text-xs text-foreground outline-none transition-colors focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50"
              >
                <option value="English">English</option>
                <option value="Hindi / हिन्दी">Hindi / हिन्दी</option>
                <option value="Gujarati / ગુજરાતી">Gujarati / ગુજરાતી</option>
                <option value="Marathi / मराठी">Marathi / मराठी</option>
                <option value="Tamil / தமிழ்">Tamil / தமிழ்</option>
                <option value="Telugu / తెలుగు">Telugu / తెలుగు</option>
                <option value="Bengali / বাংলা">Bengali / বাংলা</option>
              </select>
            </div>

            <DialogFooter className="pt-2 sm:justify-end gap-2">
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => setIsEditDialogOpen(false)}
                disabled={isSubmitting}
              >
                Cancel
              </Button>
              <Button type="submit" size="sm" disabled={isSubmitting} className="gap-2">
                {isSubmitting ? (
                  <>
                    <Loader2 className="size-3.5 animate-spin" />
                    Saving...
                  </>
                ) : (
                  <>
                    <CheckCircle2 className="size-3.5" />
                    Save Changes
                  </>
                )}
              </Button>
            </DialogFooter>
          </form>
        </DialogContent>
      </Dialog>
    </div>
  )
}
