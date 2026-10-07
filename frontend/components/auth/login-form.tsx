"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { AlertCircle, Eye, EyeOff, Lock, Mail } from "lucide-react"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Button } from "@/components/ui/button"
import { Field, FieldError, FieldGroup, FieldLabel } from "@/components/ui/field"
import { InputGroup, InputGroupAddon, InputGroupButton, InputGroupInput } from "@/components/ui/input-group"
import { Spinner } from "@/components/ui/spinner"
import { Logo } from "@/components/brand/logo"
import { isAuthenticated, login } from "@/lib/auth"
import { getErrorMessage, registerUser } from "@/lib/api"
import { UserRound } from "lucide-react"

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export function LoginForm() {
  const router = useRouter()
  const [isRegister, setIsRegister] = useState(false)
  const [name, setName] = useState("")
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [touched, setTouched] = useState({ name: false, email: false, password: false })

  useEffect(() => {
    if (isAuthenticated()) router.replace("/dashboard")
  }, [router])

  const nameError = isRegister && !name.trim() ? "Name is required." : null
  const emailError = !email.trim()
    ? "Email is required."
    : !EMAIL_PATTERN.test(email.trim())
      ? "Enter a valid email address."
      : null
  const passwordError = !password ? "Password is required." : password.length < 6 && isRegister ? "Password must be at least 6 characters." : null

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setTouched({ name: true, email: true, password: true })
    if (nameError || emailError || passwordError) return
    setSubmitting(true)
    setError(null)
    try {
      if (isRegister) {
        await registerUser({
          name: name.trim(),
          email: email.trim(),
          password: password,
        })
      }
      await login(email.trim(), password)
      router.replace("/dashboard")
    } catch (err) {
      setError(getErrorMessage(err))
      setSubmitting(false)
    }
  }

  const showNameError = touched.name && nameError
  const showEmailError = touched.email && emailError
  const showPasswordError = touched.password && passwordError

  return (
    <div className="flex w-full max-w-sm flex-col gap-8">
      <Logo className="lg:hidden" />

      <div className="flex flex-col gap-2">
        <h2 className="text-2xl font-bold tracking-tight">
          {isRegister ? "Create account" : "Welcome back"}
        </h2>
        <p className="text-sm text-muted-foreground">
          {isRegister
            ? "Register to start managing your personal health record."
            : "Sign in to continue to your health dashboard."}
        </p>
      </div>

      {error ? (
        <Alert variant="destructive" aria-live="assertive">
          <AlertCircle />
          <AlertTitle>{isRegister ? "Registration failed" : "Sign in failed"}</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      ) : null}

      <form onSubmit={handleSubmit} noValidate>
        <FieldGroup>
          {isRegister && (
            <Field data-invalid={showNameError ? true : undefined}>
              <FieldLabel htmlFor="name">Full Name</FieldLabel>
              <InputGroup className="h-10">
                <InputGroupAddon>
                  <UserRound />
                </InputGroupAddon>
                <InputGroupInput
                  id="name"
                  type="text"
                  autoComplete="name"
                  placeholder="e.g. Rahul Sharma"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  onBlur={() => setTouched((t) => ({ ...t, name: true }))}
                  aria-invalid={showNameError ? true : undefined}
                  disabled={submitting}
                />
              </InputGroup>
              {showNameError ? <FieldError>{nameError}</FieldError> : null}
            </Field>
          )}

          <Field data-invalid={showEmailError ? true : undefined}>
            <FieldLabel htmlFor="email">Email</FieldLabel>
            <InputGroup className="h-10">
              <InputGroupAddon>
                <Mail />
              </InputGroupAddon>
              <InputGroupInput
                id="email"
                type="email"
                autoComplete="email"
                placeholder="you@example.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                onBlur={() => setTouched((t) => ({ ...t, email: true }))}
                aria-invalid={showEmailError ? true : undefined}
                disabled={submitting}
              />
            </InputGroup>
            {showEmailError ? <FieldError>{emailError}</FieldError> : null}
          </Field>

          <Field data-invalid={showPasswordError ? true : undefined}>
            <FieldLabel htmlFor="password">Password</FieldLabel>
            <InputGroup className="h-10">
              <InputGroupAddon>
                <Lock />
              </InputGroupAddon>
              <InputGroupInput
                id="password"
                type={showPassword ? "text" : "password"}
                autoComplete={isRegister ? "new-password" : "current-password"}
                placeholder={isRegister ? "Create password (min 6 chars)" : "Enter your password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                onBlur={() => setTouched((t) => ({ ...t, password: true }))}
                aria-invalid={showPasswordError ? true : undefined}
                disabled={submitting}
              />
              <InputGroupAddon align="inline-end">
                <InputGroupButton
                  size="icon-xs"
                  onClick={() => setShowPassword((v) => !v)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                  aria-pressed={showPassword}
                >
                  {showPassword ? <EyeOff /> : <Eye />}
                </InputGroupButton>
              </InputGroupAddon>
            </InputGroup>
            {showPasswordError ? <FieldError>{passwordError}</FieldError> : null}
          </Field>

          <Button type="submit" size="lg" className="h-10 w-full" disabled={submitting}>
            {submitting ? <Spinner data-icon="inline-start" /> : null}
            {submitting
              ? (isRegister ? "Creating account…" : "Signing in…")
              : (isRegister ? "Create account" : "Sign in")}
          </Button>

          <div className="text-center pt-2">
            <button
              type="button"
              onClick={() => {
                setIsRegister(!isRegister)
                setError(null)
              }}
              className="text-xs text-primary font-medium hover:underline"
            >
              {isRegister
                ? "Already have an account? Sign in"
                : "Don't have an account? Create one"}
            </button>
          </div>
        </FieldGroup>
      </form>

      <p className="text-center text-xs leading-relaxed text-muted-foreground">
        AMRIT provides health guidance and does not replace professional medical advice. In an emergency, call{" "}
        <a href="tel:112" className="font-semibold text-destructive underline underline-offset-2">
          112
        </a>
        .
      </p>
    </div>
  )
}
