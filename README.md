# AMRIT — AI-Powered Multilingual Healthcare Platform (Integrated Full-Stack)

[![FastAPI](https://img.shields.io/badge/FastAPI-0.142.2-009688.svg?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-16.3.3-black.svg?style=flat&logo=next.js&logoColor=white)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19.2-61DAFB.svg?style=flat&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6.svg?style=flat&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![SQLite](https://img.shields.io/badge/SQLite-SQLAlchemy-003B57.svg?style=flat&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

**AMRIT** (*Accessible Multilingual Resource for Integrated Telehealth*) is an end-to-end full-stack healthcare platform combining a modern **Next.js 16** patient application with a high-performance **FastAPI** backend. It provides automated symptom assessment, multilingual NLP intent categorization, emergency red-flag triage, computer vision medical image screening, vaccination tracking, and centralized personal health records.

---

## 🏛 System Architecture

The integrated AMRIT platform enforces clean separation of concerns:

```
┌────────────────────────────────────────────────────────┐
│              FRONTEND (Next.js 16 + React 19)          │
│  - App Router, TypeScript, TailwindCSS v4, shadcn/ui   │
│  - Real-time SWR cache, centralized lib/api.ts client  │
│  - Responsive Patient Dashboard & Emergency Triage     │
└──────────────────────────┬─────────────────────────────┘
                           │ HTTP / JSON (Bearer JWT Auth)
                           ▼
┌────────────────────────────────────────────────────────┐
│               BACKEND API (FastAPI + Python 3)         │
│  - OAuth2 Password Bearer Authentication & Argon2      │
│  - Member 2 NLP Intent & Emergency Keyword Classifier  │
│  - Resilient AI Response Generator & Gemini Vision AI  │
│  - REST Controllers (Auth, Health, Vaccines, Chat)     │
└──────────────────────────┬─────────────────────────────┘
                           │ SQLAlchemy 2.0 ORM
                           ▼
┌────────────────────────────────────────────────────────┐
│                   DATABASE (SQLite / amrit.db)         │
│  - Users, Health Records, Vaccinations, Chat, Vision   │
└────────────────────────────────────────────────────────┘
```

---

## 📁 Project Directory Structure

```
AMRIT-FULLSTACK/
├── frontend/                     # Next.js 16 Patient Portal
│   ├── app/                      # App router layout & pages
│   │   ├── (app)/                # Protected patient routes
│   │   │   ├── dashboard/        # Central health overview & metrics
│   │   │   ├── chat/             # Interactive AI consultation
│   │   │   ├── health-records/   # Clinical entries & allergy tracking
│   │   │   ├── vaccinations/     # Immunization schedule & booster logs
│   │   │   ├── vision/           # Medical image upload & screening
│   │   │   ├── emergency/        # Urgent hotlines (112, 108) & SOS trigger
│   │   │   └── profile/          # User demographic & clinical summary
│   │   ├── login/                # Sign In & Account Creation
│   │   └── layout.tsx            # Root HTML & font providers
│   ├── components/               # UI design system & shared components
│   ├── hooks/                    # SWR data fetching hooks (use-amrit-data.ts)
│   ├── lib/                      # Centralized API service & token storage
│   ├── package.json              # Frontend dependencies & scripts
│   └── tsconfig.json             # TypeScript configuration
│
├── backend/                      # FastAPI Python Application
│   ├── auth/                     # JWT tokens, Argon2 hashing, dependencies
│   ├── database/                 # SQLAlchemy engine, session & ORM models
│   ├── nlp/                      # Intent classifier & red-flag detector
│   ├── routes/                   # API endpoint controllers
│   │   ├── auth.py               # /api/v1/auth/login
│   │   ├── users.py              # /api/v1/users/register & /me
│   │   ├── health.py             # /api/v1/health/records
│   │   ├── vaccination.py        # /api/v1/vaccinations/
│   │   ├── chat.py               # /api/v1/chat/ & history
│   │   ├── emergency.py          # /api/v1/emergency/
│   │   └── vision.py             # /api/v1/vision/analyze & history
│   ├── schemas/                  # Pydantic request/response models
│   ├── services/                 # NLP service, AI service, Gemini vision
│   ├── main.py                   # FastAPI server entry point & CORS
│   └── requirements.txt          # Python packages
│
├── .env.example                  # Unified environment variables template
├── .gitignore                    # Git ignore file for secrets and dependencies
├── package.json                  # Root monorepo scripts
└── README.md                     # Comprehensive documentation
```

---

## ⚙ Prerequisites & Requirements

- **Node.js**: v20.18.0 or higher
- **pnpm**: v9.0.0 or higher (or `npm`)
- **Python**: 3.11 or 3.12
- **Git**: 2.40+

---

## 🚀 Installation & Local Setup

### 1. Clone the Integrated Repository

```bash
git clone https://github.com/hansilpatel012/AMRIT-FULLSTACK.git
cd AMRIT-FULLSTACK
```

### 2. Configure Environment Variables

Copy `.env.example` to create local configuration files:

```bash
cp .env.example .env
```

Key environment variables:

| Variable | Description | Default |
|---|---|---|
| `NEXT_PUBLIC_API_BASE_URL` | Backend API URL accessed by frontend | `http://127.0.0.1:8000` |
| `SECRET_KEY` | Secret key used for signing JWT tokens | *(secure string)* |
| `ACCESS_TOKEN_EXPIRE_MINUTES`| Expiration time for access tokens | `1440` (24h) |
| `CORS_ORIGINS` | Allowed frontend origins for CORS | `http://localhost:3000` |
| `GEMINI_API_KEY` | *(Optional)* Google Gemini Vision key | `""` |

---

### 3. Backend Setup & Startup

Open a terminal and set up the Python backend:

```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# On macOS / Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the FastAPI server
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

The backend will start at **`http://127.0.0.1:8000`**.
Interactive Swagger documentation is available at **`http://127.0.0.1:8000/docs`**.

---

### 4. Frontend Setup & Startup

Open a second terminal for the frontend:

```bash
cd frontend

# Install dependencies
pnpm install

# Start development server
pnpm dev
```

The frontend will start at **`http://localhost:3000`**.

---

## 📡 API Contract & Integration Map

| HTTP Method | Endpoint | Authentication | Request Body / Params | Purpose |
|---|---|---|---|---|
| `GET` | `/health` | None | None | Server health status check |
| `POST` | `/api/v1/auth/login` | None | `username` (email), `password` (Form) | Login and receive Bearer JWT token |
| `POST` | `/api/v1/users/register` | None | JSON: `{ name, email, password, ... }` | Create patient account |
| `GET` | `/api/v1/users/me` | Bearer Token | None | Get current authenticated user profile |
| `GET` | `/api/v1/health/records` | Bearer Token | None | Retrieve user health & clinical records |
| `POST` | `/api/v1/health/records` | Bearer Token | JSON: `{ blood_group, allergies, conditions, notes }` | Create new clinical record entry |
| `GET` | `/api/v1/vaccinations/` | Bearer Token | None | Retrieve patient immunization records |
| `POST` | `/api/v1/vaccinations/` | Bearer Token | JSON: `{ vaccine_name, vaccination_date, status, next_due }` | Log administered vaccination |
| `POST` | `/api/v1/chat/` | Bearer Token | JSON: `{ message, language }` | AI symptom consultation & triage |
| `GET` | `/api/v1/chat/history` | Bearer Token | None | Retrieve consultation conversation history |
| `POST` | `/api/v1/emergency/` | Bearer Token | JSON: `{ message }` or query | Rapid emergency event activation |
| `POST` | `/api/v1/vision/analyze`| Bearer Token | Multipart: `image` (file), `question`, `language` | Analyze image with AI vision |
| `GET` | `/api/v1/vision/history`| Bearer Token | None | Retrieve image analysis history |
| `POST` | `/api/chat/analyze` | None | JSON: `{ raw_query, language }` | NLP intent classification endpoint |

---

## 🔐 Authentication Flow

1. **Patient Registration & Login**: The patient submits their credentials via `LoginForm`.
2. **Token Generation**: The backend validates the password hash with Argon2 and signs a Bearer JWT containing the user ID in the `sub` claim.
3. **Client Storage**: The token is saved in client storage (`localStorage` key: `amrit_access_token`) managed by `lib/token-storage.ts`.
4. **Authenticated Requests**: All authenticated API calls include `Authorization: Bearer <token>`.
5. **Session Expiry & Guarding**: Unauthenticated users or expired sessions (401 response) are gracefully redirected to `/login` by `AuthGuard`.

---

## 🧪 Testing

### Backend Unit & Integration Tests

Run the built-in test suites:

```bash
cd backend
python test_nlp.py
python test_nlp_service.py
```

### Full Frontend Production Build

Verify the Next.js bundle and TypeScript types:

```bash
cd frontend
pnpm exec tsc --noEmit
pnpm build
```

---

## 🚢 Deployment Guidelines

### Frontend (Vercel)
- **Root Directory:** `frontend`
- **Framework Preset:** Next.js
- **Install Command:** `pnpm install`
- **Build Command:** `pnpm build`
- **Output Directory:** `.next`
- **Node.js Version:** `20.x`
- **Environment Variables:**
  - `NEXT_PUBLIC_API_BASE_URL` *(Mandatory)*: Your Render backend URL (e.g. `https://amrit-backend.onrender.com`)
  - `NEXT_PUBLIC_DEMO_MODE` *(Optional)*: `false`

### Backend & Database (Render + Render PostgreSQL)
- **Root Directory:** `backend`
- **Runtime:** Python `3.12`
- **Build Command:** `pip install --upgrade pip && pip install -r requirements.txt`
- **Pre-Deploy / Migration Command:** `alembic upgrade head`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Health Check Path:** `/health`
- **Environment Variables:**
  - `DATABASE_URL` *(Mandatory)*: Internal PostgreSQL URL from Render PostgreSQL
  - `SECRET_KEY` *(Mandatory)*: Strong random string (>= 32 characters)
  - `CORS_ORIGINS` *(Mandatory)*: Production Vercel URL (comma-separated if multiple)
  - `CORS_ORIGIN_REGEX` *(Optional)*: Explicitly restricted regex for Vercel preview URLs
  - `ALGORITHM` *(Optional)*: `HS256`
  - `ACCESS_TOKEN_EXPIRE_MINUTES` *(Optional)*: `1440`
  - `GEMINI_API_KEY` *(Optional)*: Google Gemini API key (falls back to local clinical engines if unset)
  - `GEMINI_VISION_MODEL` *(Optional)*: `gemini-2.5-flash`
  - `MEMBER1_API_URL` *(Optional)*: Leave unset unless the separate RAG/NLP microservice is deployed

### Database Migrations (Alembic)
- Local SQLite development uses `sqlite:///./amrit.db` when `DATABASE_URL` is unset.
- Production PostgreSQL uses Alembic (`backend/alembic/`) instead of `Base.metadata.create_all()`.
- Run `alembic upgrade head` from `backend/` to initialize or upgrade the PostgreSQL schema.
- **Note on Vision Uploads:** Render's local filesystem is ephemeral, so files saved under `uploads/images` do not persist across restarts/redeploys (structured analysis records persist in PostgreSQL).

---

## 📄 License & Medical Disclaimer

**Medical Disclaimer**: AMRIT is designed for informational guidance, patient education, and symptom triage. It does NOT replace professional medical diagnosis, advice, or treatment. In medical emergencies, immediately contact local emergency services (112 / 108).

Licensed under the [MIT License](LICENSE).
