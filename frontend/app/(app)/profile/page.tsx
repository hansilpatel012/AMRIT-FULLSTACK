"use client"

import {
  UserRound,
  Mail,
  ShieldCheck,
  LogOut,
  Calendar,
  Globe,
  MapPin,
  Heart,
  FileHeart,
  Syringe,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Skeleton } from "@/components/ui/skeleton"
import { Badge } from "@/components/ui/badge"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import {
  useCurrentUser,
  useHealthRecords,
  useVaccinations,
} from "@/hooks/use-amrit-data"
import { logout } from "@/lib/auth"
import { getDisplayName, getInitials } from "@/lib/format"

export default function ProfilePage() {
  const { data: user, isLoading: userLoading } = useCurrentUser()
  const { data: records } = useHealthRecords()
  const { data: vaccines } = useVaccinations()

  const displayName = getDisplayName(user)
  const initials = getInitials(user)

  return (
    <div className="flex flex-col gap-6 max-w-4xl pb-12">
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="flex size-11 items-center justify-center rounded-2xl bg-primary/10 text-primary">
          <UserRound className="size-6" />
        </div>
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Patient Profile</h1>
          <p className="text-sm text-muted-foreground">
            Account identity, personal medical parameters, and security details
          </p>
        </div>
      </div>

      {/* User Info Card */}
      <Card className="shadow-sm">
        <CardHeader className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b">
          <div className="flex items-center gap-4">
            <Avatar className="size-16 border-2 border-primary/20">
              <AvatarFallback className="bg-primary/15 text-lg font-bold text-primary">
                {initials}
              </AvatarFallback>
            </Avatar>
            <div>
              <h2 className="text-xl font-bold text-foreground">
                {userLoading ? <Skeleton className="h-6 w-40" /> : displayName || "Patient"}
              </h2>
              <div className="flex items-center gap-2 mt-1 text-xs text-muted-foreground">
                <Mail className="size-3.5" />
                <span>{userLoading ? <Skeleton className="h-4 w-32" /> : user?.email || "No email"}</span>
              </div>
            </div>
          </div>

          <Button variant="outline" size="sm" onClick={() => logout()} className="text-destructive hover:bg-destructive/10">
            <LogOut data-icon="inline-start" />
            Sign Out
          </Button>
        </CardHeader>

        <CardContent className="pt-6">
          <div className="grid gap-6 sm:grid-cols-2">
            <div>
              <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">
                Account ID
              </p>
              <p className="mt-1 text-sm font-mono font-medium text-foreground">
                #{user?.id ?? "1"}
              </p>
            </div>

            <div>
              <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">
                Primary Language
              </p>
              <div className="mt-1 flex items-center gap-2 text-sm text-foreground">
                <Globe className="size-4 text-muted-foreground" />
                <span>{user?.language ?? "English / Multilingual"}</span>
              </div>
            </div>

            <div>
              <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">
                Age & Gender
              </p>
              <p className="mt-1 text-sm text-foreground">
                {user?.age ? `${user.age} years old` : "Not specified"} · {user?.gender ?? "Not specified"}
              </p>
            </div>

            <div>
              <p className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">
                Location
              </p>
              <div className="mt-1 flex items-center gap-2 text-sm text-foreground">
                <MapPin className="size-4 text-muted-foreground" />
                <span>{user?.location ?? "Registered Patient"}</span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Clinical Summary Cards */}
      <div className="grid gap-4 sm:grid-cols-3">
        <Card className="p-4">
          <div className="flex items-center gap-3">
            <div className="flex size-10 items-center justify-center rounded-xl bg-primary/10 text-primary">
              <FileHeart className="size-5" />
            </div>
            <div>
              <p className="text-xs font-semibold text-muted-foreground">Clinical Records</p>
              <p className="text-xl font-bold">{records?.length ?? 0} Recorded</p>
            </div>
          </div>
        </Card>

        <Card className="p-4">
          <div className="flex items-center gap-3">
            <div className="flex size-10 items-center justify-center rounded-xl bg-teal/15 text-teal">
              <Syringe className="size-5" />
            </div>
            <div>
              <p className="text-xs font-semibold text-muted-foreground">Vaccinations</p>
              <p className="text-xl font-bold">{vaccines?.length ?? 0} Administered</p>
            </div>
          </div>
        </Card>

        <Card className="p-4">
          <div className="flex items-center gap-3">
            <div className="flex size-10 items-center justify-center rounded-xl bg-warning/15 text-warning">
              <ShieldCheck className="size-5" />
            </div>
            <div>
              <p className="text-xs font-semibold text-muted-foreground">Data Privacy</p>
              <p className="text-sm font-bold text-primary">Encrypted Local SQLite</p>
            </div>
          </div>
        </Card>
      </div>
    </div>
  )
}
