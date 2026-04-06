# NovaNews — Deployment Guide
## GCP Cloud Run (Backend) + Vercel (Frontend)

---

## How They're Linked

```
Vercel (Next.js)
  │
  │  HTTPS requests with Clerk JWT
  │  Origin: https://novanews.vercel.app
  ▼
GCP Cloud Run (FastAPI)          ←── CORS must whitelist Vercel URL
  │
  │  Unix socket connection
  ▼
GCP Cloud SQL (PostgreSQL)       ←── your existing DB
```

The two critical env vars that link them:
- Backend needs `FRONTEND_URL` → used in CORS to allow Vercel's origin
- Frontend needs `NEXT_PUBLIC_API_URL` → the Cloud Run service URL

---

## Part 1 — Backend to GCP Cloud Run

### Step 1 — Install & authenticate gcloud

```bash
# Install gcloud CLI if not already
brew install --cask google-cloud-sdk   # macOS
# or: https://cloud.google.com/sdk/docs/install

gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

### Step 2 — Enable required GCP APIs

```bash
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  sqladmin.googleapis.com \
  artifactregistry.googleapis.com
```

### Step 3 — Get your Cloud SQL instance connection name

```bash
gcloud sql instances describe YOUR_INSTANCE_NAME --format="value(connectionName)"
# Output looks like: your-project:asia-south1:your-instance
```

Save this — it goes in your DATABASE_URL.

### Step 4 — Write your Dockerfile (in backend/)

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}"]
```

### Step 5 — Build and push the image

```bash
cd backend/

gcloud builds submit \
  --tag gcr.io/YOUR_PROJECT_ID/novanews-backend \
  --timeout=10m
```

### Step 6 — Deploy to Cloud Run

```bash
gcloud run deploy novanews-backend \
  --image gcr.io/YOUR_PROJECT_ID/novanews-backend \
  --platform managed \
  --region asia-south1 \
  --add-cloudsql-instances YOUR_PROJECT:asia-south1:YOUR_INSTANCE \
  --set-env-vars "\
DATABASE_URL=postgresql+pg8000://DB_USER:DB_PASSWORD@/DB_NAME?unix_sock=/cloudsql/YOUR_PROJECT:asia-south1:YOUR_INSTANCE/.s.PGSQL.5432,\
GEMINI_API_KEY=your_gemini_key,\
NEWSAPI_KEY=your_newsapi_key,\
CLERK_DOMAIN=your-app.clerk.accounts.dev,\
FRONTEND_URL=https://novanews.vercel.app" \
  --allow-unauthenticated \
  --memory 1Gi \
  --timeout 60
```

> ⚠️ Replace: `YOUR_PROJECT_ID`, `YOUR_INSTANCE`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`

### Step 7 — Get your backend URL

After deploy, gcloud prints:
```
Service URL: https://novanews-backend-xxxxxxxxxx-el.a.run.app
```

**Copy this URL — you need it for Vercel.**

### Step 8 — Verify backend is live

```bash
curl https://novanews-backend-xxxxxxxxxx-el.a.run.app/health
# Expected: {"status": "ok"}
```

---

## Part 2 — Frontend to Vercel

### Step 1 — Push frontend to GitHub

```bash
cd frontend/
git init
git add .
git commit -m "initial commit"
git remote add origin https://github.com/YOUR_USERNAME/novanews-frontend.git
git push -u origin main
```

### Step 2 — Import to Vercel

1. Go to https://vercel.com/new
2. Import your GitHub repo
3. Framework preset: **Next.js** (auto-detected)
4. Root directory: `frontend/` (if your repo has both frontend + backend)

### Step 3 — Set environment variables in Vercel dashboard

Go to: Project → Settings → Environment Variables

| Name | Value |
|---|---|
| `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` | `pk_live_...` from Clerk dashboard |
| `CLERK_SECRET_KEY` | `sk_live_...` from Clerk dashboard |
| `NEXT_PUBLIC_API_URL` | `https://novanews-backend-xxxxxxxxxx-el.a.run.app` |

### Step 4 — Deploy

Click **Deploy**. Vercel builds and gives you:
```
https://novanews.vercel.app
```

---

## Part 3 — Link them together (critical step most people miss)

### Update CORS on backend with real Vercel URL

Once you have the Vercel URL, redeploy backend with the correct origin:

```bash
gcloud run services update novanews-backend \
  --region asia-south1 \
  --update-env-vars FRONTEND_URL=https://novanews.vercel.app
```

### Update Clerk allowed origins

In your Clerk dashboard → Configure → Domains:
- Add `https://novanews.vercel.app` as an allowed origin
- Add `https://novanews-backend-xxxxxxxxxx-el.a.run.app` if you're making server-side Clerk calls

### Update Clerk JWT settings

In Clerk dashboard → Configure → Sessions → Customize session token:
Make sure the JWT includes `sub` (it does by default — just verify).

---

## Part 4 — main.py CORS config (must match exactly)

```python
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import news, library, ai

app = FastAPI(title="NovaNews API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.environ.get("FRONTEND_URL", "http://localhost:3000"),
        "http://localhost:3000",  # for local dev
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(news.router, prefix="/news", tags=["News"])
app.include_router(library.router, prefix="/library", tags=["Library"])
app.include_router(ai.router, prefix="/ai", tags=["AI"])

@app.get("/health")
def health():
    return {"status": "ok"}
```

---

## Part 5 — Local dev setup (before deploying)

### Backend

```bash
cd backend/
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# .env file for local dev:
cat > .env << EOF
DATABASE_URL=postgresql+psycopg2://postgres:password@localhost:5432/postgres
GEMINI_API_KEY=your_key
NEWSAPI_KEY=your_key
CLERK_DOMAIN=your-app.clerk.accounts.dev
FRONTEND_URL=http://localhost:3000
EOF

uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend/
npm install

# .env.local:
cat > .env.local << EOF
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
CLERK_SECRET_KEY=sk_test_...
NEXT_PUBLIC_API_URL=http://localhost:8000
EOF

npm run dev
```

---

## Common Errors & Fixes

| Error | Cause | Fix |
|---|---|---|
| `CORS blocked` | FRONTEND_URL doesn't match Vercel URL exactly | Update Cloud Run env var, redeploy |
| `401 Unauthorized` | Clerk JWT not being sent or CLERK_DOMAIN wrong | Check `useAPI()` hook attaches Bearer token; verify CLERK_DOMAIN |
| `500 on /library/` | User not in users table | Tool auto-provisions — check DB connection string |
| `Cloud Run can't reach Cloud SQL` | Missing `--add-cloudsql-instances` flag | Redeploy with the flag |
| `unix_sock` connection error | Wrong socket path in DATABASE_URL | Path must be `/cloudsql/PROJECT:REGION:INSTANCE/.s.PGSQL.5432` |
| `Module not found` on Cloud Run | requirements.txt missing a package | Add it, rebuild image |

---

## requirements.txt

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
crewai==0.80.0
langchain-google-genai==1.0.10
google-generativeai==0.8.3
sqlalchemy==2.0.36
pg8000==1.31.2
pydantic==2.9.2
httpx==0.27.2
pyjwt[crypto]==2.9.0
cryptography==43.0.3
python-dotenv==1.0.1
```