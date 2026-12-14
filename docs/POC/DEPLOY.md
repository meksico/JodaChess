# JodaChess — Google Cloud Run Deployment & Free-Tier Guardrails (`europe-west1`)

> **Target Architecture:** Single Cloud Run container (`Dockerfile` multi-stage build: React/TS/Tailwind PWA + Stockfish 19 `lite-single` WASM + FastAPI backend) + Firebase Auth (Google Sign-In) + Cloud Firestore Native Mode (`europe-west1`).  
> **Linked Requirements:** `REQ-INFRA-001`, `REQ-INFRA-002`, `REQ-INFRA-003`, `REQ-DIAG-001`, `REQ-QA-002`.

---

## 1. Cost Model & Always-Free Guardrails

JodaChess is engineered to run a POC user-feedback study at **$0 / near-$0 per month**:

| Component | Configuration | Free-Tier / Cost Guardrail |
| --- | --- | --- |
| **Chess Engine** | `chess.js` + `stockfish.wasm` (`lite-single`) in browser Web Worker | **$0 server CPU** — all chess search runs on the user's device |
| **Cloud Run** | `europe-west1` (Tier-1), `--min-instances=0`, `--max-instances=3`, `1 vCPU`, `512Mi` | Scales to zero when idle; Tier-1 free quota covers ~2M requests / 180k vCPU-sec / 360k GiB-sec per month |
| **Cloud Firestore** | Native Mode in `europe-west1` (`(default)` database) | 1 GiB storage + 50k reads / 20k writes / 20k deletes per day free |
| **Firebase Auth** | Google Sign-In provider | Unlimited free Google Sign-In authentications |
| **Gemini Flash** | `gemini-3.5-flash-lite` with selective trigger gating (`REQ-COACH-002`) | Skips routine player moves; falls back cleanly to deterministic bilingual templates if quota/key unavailable |

---

## 2. One-Time GCP & Firebase Setup

### 2.1 Install & Authenticate `gcloud`
```bash
gcloud auth login
export GOOGLE_CLOUD_PROJECT="jodachess-poc"
gcloud config set project "${GOOGLE_CLOUD_PROJECT}"
```

### 2.2 Enable Required APIs
```bash
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  firestore.googleapis.com \
  secretmanager.googleapis.com
```

### 2.3 Provision Cloud Firestore Native Mode (`europe-west1`)
```bash
gcloud firestore databases create \
  --location=europe-west1 \
  --type=firestore-native
```
*(Skip if the `(default)` Firestore database already exists in `europe-west1`.)*

### 2.4 Store `GEMINI_API_KEY` in GCP Secret Manager (`RULE-SEC`)
Never commit `GEMINI_API_KEY` into git, `.env`, or Docker images. Store it in Secret Manager and grant access to the Cloud Run runtime service account:

```bash
# 1. Create the secret (enter your key via stdin, avoiding shell history leaks)
printf '%s' "PASTE_YOUR_GEMINI_API_KEY" | \
  gcloud secrets create jodachess-gemini-api-key --data-file=-

# 2. Grant Secret Accessor to the default Compute/Cloud Run service account
PROJECT_NUMBER="$(gcloud projects describe "${GOOGLE_CLOUD_PROJECT}" --format='value(projectNumber)')"
gcloud secrets add-iam-policy-binding jodachess-gemini-api-key \
  --member="serviceAccount:${PROJECT_NUMBER}-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

### 2.5 Configure Firebase Auth (Google Sign-In)
1. Open [Firebase Console](https://console.firebase.google.com/) and attach your GCP project (`jodachess-poc`).
2. Go to **Authentication → Sign-in method** and enable **Google**.
3. Go to **Project Settings → General → Your apps** and add a **Web App** to obtain the **non-secret** client identifiers:
   - `FIREBASE_WEB_API_KEY`
   - `FIREBASE_AUTH_DOMAIN` (usually `jodachess-poc.firebaseapp.com`)
   - `FIREBASE_APP_ID`
4. After your first Cloud Run deploy, add the resulting `*.run.app` hostname under **Authentication → Settings → Authorized domains** so Google Sign-In popups succeed.

> **Why no COOP/COEP headers?** JodaChess deliberately uses single-threaded Stockfish `lite-single` WASM (`/engine/*.wasm`) so the server does **not** send `Cross-Origin-Opener-Policy: same-origin`, which would otherwise break Firebase Google Sign-In popups.

---

## 3. Deploy to Cloud Run (`europe-west1`)

### 3.1 Preview the Deployment (`--dry-run`)
```bash
export GOOGLE_CLOUD_PROJECT="jodachess-poc"
export FIREBASE_WEB_API_KEY="<your-public-web-api-key>"
export FIREBASE_APP_ID="<your-firebase-web-app-id>"
export ADMIN_EMAILS="you@example.com"
# Optional: restrict POC access to invited tester emails
# export ALLOWED_EMAILS="you@example.com,tester1@example.com"

./scripts/deploy_cloud_run.sh --dry-run
```

### 3.2 Execute Live Deployment
```bash
./scripts/deploy_cloud_run.sh
```

The script automatically:
- Builds the multi-stage `Dockerfile` remotely via Cloud Build (compiling `frontend/dist` + Stockfish WASM and packaging the non-root Python 3.12 FastAPI runtime).
- Deploys to **`europe-west1`** with `--min-instances=0`, `--max-instances=3`, `--memory=512Mi`, `--cpu=1`, `--port=8080`, and `--allow-unauthenticated` (API endpoints require verified Firebase ID JWTs).
- Mounts `GEMINI_API_KEY` from Secret Manager (`jodachess-gemini-api-key:latest`).
- Uses `|` delimiter escaping (`^|^`) for `--set-env-vars` so both comma-separated lists and `@` in `ADMIN_EMAILS` / `ALLOWED_EMAILS` never split unexpectedly.
- Runs post-deploy smoke checks against `GET /api/health` and `GET /api/auth/config`.

---

### 3.1 Standing Operator Authorization (decided 2026-12-09, Story `#85`)

The operator (Eugene) has **pre-authorized agents** to run, without asking again, for any story whose acceptance criteria include a Cloud Run rollout:

- `scripts/deploy_cloud_run.sh` against project `jodachess`, service `jodachess-poc`, region `europe-west1`, using the already-authenticated local `gcloud` account.
- Env values are **read from the live service** (`gcloud run services describe jodachess-poc --format=json`) and exported into the shell only; never print or commit `FIREBASE_WEB_API_KEY`, `ADMIN_EMAILS`, or secrets.
- Missing Firestore composite indexes from `firestore.indexes.json` are created with `gcloud firestore indexes composite create --async`.
- Mandatory sequence: tests/E2E green -> atomic commit & push -> `--dry-run` -> real deploy -> verify `/api/health` version, playable-module count, and `/api/auth/config` -> record telemetry/ledger.

Still requires an explicit new request: changing region/project/service, raising `--max-instances` above `3` or `min-instances` above `0`, enabling paid services, deleting services/indexes/data, or rolling back production traffic.

## 4. Local Docker Monolith Smoke Test (Offline Mode)

Verify the exact production container locally without any GCP credentials:

```bash
docker build -t jodachess:local .

docker run --rm -p 127.0.0.1:8080:8080 \
  -e PORT=8080 \
  -e APP_ENV=local \
  -e AUTH_PROVIDER=dev \
  -e STORAGE_PROVIDER=memory \
  -e COACH_PROVIDER=deterministic \
  -e ADMIN_EMAILS=player@jodachess.local \
  jodachess:local
```

Then verify:
```bash
curl -fsS http://127.0.0.1:8080/api/health
curl -fsS http://127.0.0.1:8080/api/auth/config
curl -fsSI http://127.0.0.1:8080/manifest.webmanifest
```
Open `http://127.0.0.1:8080/play?mode=sparring&level=1` in your browser.

---

## 5. Mandatory GCP Billing Budget Alerts (`$1` & `$5`)

Configure billing alerts immediately after creating the project to guarantee zero billing surprises:

### Option A — Google Cloud Console (Recommended)
1. Navigate to **Billing → Budgets & alerts → Create Budget**.
2. **Budget 1 — Micro-Spend Early Warning (`$1.00 / month`):**
   - Scope: Project `jodachess-poc`, all services.
   - Amount: `$1.00 USD` (monthly).
   - Alert thresholds: **`50%` (`$0.50`)**, **`90%` (`$0.90`)**, **`100%` (`$1.00`)** on **Actual** and **Forecasted** spend.
   - Notifications: Email billing administrators.
3. **Budget 2 — Hard-Awareness Ceiling (`$5.00 / month`):**
   - Scope: Project `jodachess-poc`, all services.
   - Amount: `$5.00 USD` (monthly).
   - Alert thresholds: **`50%` (`$2.50`)**, **`80%` (`$4.00`)**, **`100%` (`$5.00`)**.

### Option B — CLI (`gcloud billing budgets create`)
```bash
BILLING_ACCOUNT_ID="$(gcloud billing projects describe "${GOOGLE_CLOUD_PROJECT}" \
  --format='value(billingAccountName)' | awk -F/ '{print $2}')"

gcloud billing budgets create \
  --billing-account="${BILLING_ACCOUNT_ID}" \
  --display-name="JodaChess POC $1 Guardrail" \
  --budget-amount=1USD \
  --filter-projects="projects/${GOOGLE_CLOUD_PROJECT}" \
  --threshold-rule=percent=0.5 \
  --threshold-rule=percent=0.9 \
  --threshold-rule=percent=1.0

gcloud billing budgets create \
  --billing-account="${BILLING_ACCOUNT_ID}" \
  --display-name="JodaChess POC $5 Ceiling" \
  --budget-amount=5USD \
  --filter-projects="projects/${GOOGLE_CLOUD_PROJECT}" \
  --threshold-rule=percent=0.5 \
  --threshold-rule=percent=0.8 \
  --threshold-rule=percent=1.0
```

---

## 6. Operations, Diagnostics & Rollback

### Inspect Live Logs
```bash
gcloud run services logs read jodachess-poc \
  --project="${GOOGLE_CLOUD_PROJECT}" \
  --region=europe-west1 \
  --limit=50
```

### Roll Back to a Previous Revision
```bash
gcloud run revisions list \
  --service=jodachess-poc \
  --project="${GOOGLE_CLOUD_PROJECT}" \
  --region=europe-west1

gcloud run services update-traffic jodachess-poc \
  --project="${GOOGLE_CLOUD_PROJECT}" \
  --region=europe-west1 \
  --to-revisions="<PREVIOUS_REVISION_NAME>=100"
```

### Emergency Scale-Down / Pause
If a billing alert fires unexpectedly, you can immediately remove public access or switch the coach to deterministic offline mode without code changes:
```bash
gcloud run services update jodachess-poc \
  --project="${GOOGLE_CLOUD_PROJECT}" \
  --region=europe-west1 \
  --update-env-vars="COACH_PROVIDER=deterministic"
```
