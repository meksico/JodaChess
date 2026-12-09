#!/usr/bin/env bash
# Repeatable Cloud Run deployment script for JodaChess (REQ-INFRA-001, REQ-INFRA-003).
# Targets Tier-1 Always-Free region europe-west1 with scale-to-zero and max-instances=3.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

SERVICE_NAME="${CLOUD_RUN_SERVICE:-jodachess-poc}"
REGION="${GOOGLE_CLOUD_REGION:-europe-west1}"
PROJECT_ID="${GOOGLE_CLOUD_PROJECT:-}"
FIREBASE_PROJECT_ID="${FIREBASE_PROJECT_ID:-}"
FIRESTORE_DATABASE="${FIRESTORE_DATABASE:-(default)}"

AUTH_PROVIDER="${AUTH_PROVIDER:-firebase}"
STORAGE_PROVIDER="${STORAGE_PROVIDER:-firestore}"
COACH_PROVIDER="${COACH_PROVIDER:-gemini}"
GEMINI_MODEL="${GEMINI_MODEL:-gemini-3.5-flash-lite}"
GEMINI_SECRET_NAME="${GEMINI_SECRET_NAME:-jodachess-gemini-api-key}"
ACTIVE_PLAYABLE_RELEASES="${ACTIVE_PLAYABLE_RELEASES:-v0.2.0,v0.3.0,v0.4.0}"

FIREBASE_WEB_API_KEY="${FIREBASE_WEB_API_KEY:-}"
FIREBASE_AUTH_DOMAIN="${FIREBASE_AUTH_DOMAIN:-}"
FIREBASE_APP_ID="${FIREBASE_APP_ID:-}"
ADMIN_EMAILS="${ADMIN_EMAILS:-}"
ALLOWED_EMAILS="${ALLOWED_EMAILS:-}"

MIN_INSTANCES="${CLOUD_RUN_MIN_INSTANCES:-0}"
MAX_INSTANCES="${CLOUD_RUN_MAX_INSTANCES:-3}"
MEMORY="${CLOUD_RUN_MEMORY:-512Mi}"
CPU="${CLOUD_RUN_CPU:-1}"
CONCURRENCY="${CLOUD_RUN_CONCURRENCY:-80}"
TIMEOUT="${CLOUD_RUN_TIMEOUT:-60}"

DRY_RUN=false
SKIP_SMOKE=false

usage() {
  cat <<'EOF'
Usage: scripts/deploy_cloud_run.sh [OPTIONS]

Deploy the JodaChess single-container monolith (FastAPI + React PWA) to Google Cloud Run
in Tier-1 Always-Free region europe-west1 (--min-instances=0, --max-instances=3).

Options:
  --project <id>     Google Cloud project ID (or set GOOGLE_CLOUD_PROJECT)
  --service <name>   Cloud Run service name (default: jodachess-poc)
  --region <region>  Cloud Run region (default: europe-west1)
  --dry-run          Validate configuration and print exact gcloud commands without deploying
  --skip-smoke       Skip post-deploy /api/health and /api/auth/config curl verification
  -h, --help         Show this help message

Required Environment Variables (production Firebase + Firestore + Gemini mode):
  GOOGLE_CLOUD_PROJECT   GCP project ID (or pass --project)
  FIREBASE_WEB_API_KEY   Public Firebase Web SDK API key (not a server secret)
  FIREBASE_APP_ID        Public Firebase Web App ID

Optional Environment Variables:
  FIREBASE_PROJECT_ID    Defaults to GOOGLE_CLOUD_PROJECT
  FIREBASE_AUTH_DOMAIN   Defaults to <FIREBASE_PROJECT_ID>.firebaseapp.com
  FIRESTORE_DATABASE     Defaults to (default)
  GEMINI_SECRET_NAME     Secret Manager name for GEMINI_API_KEY (default: jodachess-gemini-api-key)
  GEMINI_MODEL           Defaults to gemini-3.5-flash-lite
  ADMIN_EMAILS           Comma-separated admin emails unlocking /admin/feedback
  ALLOWED_EMAILS         Optional comma-separated tester email allowlist
  AUTH_PROVIDER          firebase (default) | dev
  STORAGE_PROVIDER       firestore (default) | memory
  COACH_PROVIDER         gemini (default) | deterministic
  ACTIVE_PLAYABLE_RELEASES Comma-separated playable releases (default: v0.2.0,v0.3.0,v0.4.0)

See docs/DEPLOY.md for Secret Manager, Firebase Authorized Domains, and $1/$5 budget alerts.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --project)
      if [[ $# -lt 2 ]]; then
        echo "ERROR: --project requires a value." >&2
        exit 2
      fi
      PROJECT_ID="$2"
      shift 2
      ;;
    --service)
      if [[ $# -lt 2 ]]; then
        echo "ERROR: --service requires a value." >&2
        exit 2
      fi
      SERVICE_NAME="$2"
      shift 2
      ;;
    --region)
      if [[ $# -lt 2 ]]; then
        echo "ERROR: --region requires a value." >&2
        exit 2
      fi
      REGION="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=true
      shift
      ;;
    --skip-smoke)
      SKIP_SMOKE=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "ERROR: Unknown option '$1'. Run with --help for usage." >&2
      exit 2
      ;;
  esac
done

if [[ -z "${PROJECT_ID}" ]]; then
  echo "ERROR: GOOGLE_CLOUD_PROJECT is required (export GOOGLE_CLOUD_PROJECT or pass --project)." >&2
  exit 1
fi

if [[ -z "${FIREBASE_PROJECT_ID}" ]]; then
  FIREBASE_PROJECT_ID="${PROJECT_ID}"
fi

if [[ -z "${FIREBASE_AUTH_DOMAIN}" ]]; then
  FIREBASE_AUTH_DOMAIN="${FIREBASE_PROJECT_ID}.firebaseapp.com"
fi

if [[ "${AUTH_PROVIDER}" == "firebase" ]]; then
  if [[ -z "${FIREBASE_WEB_API_KEY}" ]]; then
    echo "ERROR: FIREBASE_WEB_API_KEY is required when AUTH_PROVIDER=firebase." >&2
    exit 1
  fi
  if [[ -z "${FIREBASE_APP_ID}" ]]; then
    echo "ERROR: FIREBASE_APP_ID is required when AUTH_PROVIDER=firebase." >&2
    exit 1
  fi
fi

if [[ "${COACH_PROVIDER}" == "gemini" && -z "${GEMINI_SECRET_NAME}" ]]; then
  echo "ERROR: GEMINI_SECRET_NAME is required when COACH_PROVIDER=gemini." >&2
  exit 1
fi

if [[ ! -f "${REPO_ROOT}/Dockerfile" ]]; then
  echo "ERROR: Dockerfile not found at ${REPO_ROOT}/Dockerfile." >&2
  exit 1
fi

# Build Cloud Run --set-env-vars payload using '|' as delimiter so both
# comma-separated lists and '@' in ADMIN_EMAILS / ALLOWED_EMAILS are preserved.
ENV_PAIRS=(
  "APP_ENV=production"
  "AUTH_PROVIDER=${AUTH_PROVIDER}"
  "STORAGE_PROVIDER=${STORAGE_PROVIDER}"
  "COACH_PROVIDER=${COACH_PROVIDER}"
  "GOOGLE_CLOUD_PROJECT=${PROJECT_ID}"
  "GOOGLE_CLOUD_REGION=${REGION}"
  "FIREBASE_PROJECT_ID=${FIREBASE_PROJECT_ID}"
  "FIRESTORE_DATABASE=${FIRESTORE_DATABASE}"
  "GEMINI_MODEL=${GEMINI_MODEL}"
  "ACTIVE_PLAYABLE_RELEASES=${ACTIVE_PLAYABLE_RELEASES}"
)

if [[ -n "${FIREBASE_WEB_API_KEY}" ]]; then
  ENV_PAIRS+=("FIREBASE_WEB_API_KEY=${FIREBASE_WEB_API_KEY}")
fi
if [[ -n "${FIREBASE_AUTH_DOMAIN}" ]]; then
  ENV_PAIRS+=("FIREBASE_AUTH_DOMAIN=${FIREBASE_AUTH_DOMAIN}")
fi
if [[ -n "${FIREBASE_APP_ID}" ]]; then
  ENV_PAIRS+=("FIREBASE_APP_ID=${FIREBASE_APP_ID}")
fi
if [[ -n "${ADMIN_EMAILS}" ]]; then
  ENV_PAIRS+=("ADMIN_EMAILS=${ADMIN_EMAILS}")
fi
if [[ -n "${ALLOWED_EMAILS}" ]]; then
  ENV_PAIRS+=("ALLOWED_EMAILS=${ALLOWED_EMAILS}")
fi

ENV_VARS_ARG="^|^$(IFS='|'; echo "${ENV_PAIRS[*]}")"

DEPLOY_CMD=(
  gcloud run deploy "${SERVICE_NAME}"
  "--project=${PROJECT_ID}"
  "--region=${REGION}"
  "--source=${REPO_ROOT}"
  "--platform=managed"
  "--allow-unauthenticated"
  "--port=8080"
  "--cpu=${CPU}"
  "--memory=${MEMORY}"
  "--concurrency=${CONCURRENCY}"
  "--timeout=${TIMEOUT}"
  "--min-instances=${MIN_INSTANCES}"
  "--max-instances=${MAX_INSTANCES}"
  "--set-env-vars=${ENV_VARS_ARG}"
)

if [[ "${COACH_PROVIDER}" == "gemini" ]]; then
  DEPLOY_CMD+=("--set-secrets=GEMINI_API_KEY=${GEMINI_SECRET_NAME}:latest")
fi

echo "==> JodaChess Cloud Run Deployment Plan"
echo "    Project        : ${PROJECT_ID}"
echo "    Service        : ${SERVICE_NAME}"
echo "    Region         : ${REGION}"
echo "    Adapters       : auth=${AUTH_PROVIDER}, storage=${STORAGE_PROVIDER}, coach=${COACH_PROVIDER}"
echo "    Releases       : ${ACTIVE_PLAYABLE_RELEASES}"
echo "    Scaling        : min=${MIN_INSTANCES}, max=${MAX_INSTANCES}, cpu=${CPU}, mem=${MEMORY}"
if [[ "${COACH_PROVIDER}" == "gemini" ]]; then
  echo "    Gemini Secret  : ${GEMINI_SECRET_NAME}:latest -> GEMINI_API_KEY"
fi

if [[ "${DRY_RUN}" == "true" ]]; then
  echo ""
  echo "[DRY-RUN] Would execute:"
  printf '  %s' "${DEPLOY_CMD[0]}"
  for arg in "${DEPLOY_CMD[@]:1}"; do
    printf ' %q' "${arg}"
  done
  echo ""
  echo ""
  echo "[DRY-RUN] Post-deploy verification:"
  echo '  curl -fsS "https://<service-url>/api/health"'
  echo '  curl -fsS "https://<service-url>/api/auth/config"'
  echo ""
  echo '[DRY-RUN] Reminder: Add the Cloud Run *.run.app hostname to Firebase Authorized Domains'
  echo '          and confirm GCP Billing Budget alerts ($1 and $5) are enabled (see docs/DEPLOY.md).'
  exit 0
fi

if ! command -v gcloud >/dev/null 2>&1; then
  echo "ERROR: gcloud CLI is not installed. Install Google Cloud SDK: https://cloud.google.com/sdk/docs/install" >&2
  exit 1
fi

echo ""
echo "==> Deploying ${SERVICE_NAME} to Cloud Run (${REGION})..."
"${DEPLOY_CMD[@]}"

SERVICE_URL="$(
  gcloud run services describe "${SERVICE_NAME}" \
    "--project=${PROJECT_ID}" \
    "--region=${REGION}" \
    "--format=value(status.url)"
)"

echo ""
echo "==> Deployed URL: ${SERVICE_URL}"

if [[ "${SKIP_SMOKE}" == "false" ]]; then
  echo "==> Running post-deploy smoke checks..."
  curl -fsS "${SERVICE_URL}/api/health"
  echo ""
  curl -fsS "${SERVICE_URL}/api/auth/config"
  echo ""
fi

HOST_ONLY="${SERVICE_URL#https://}"
HOST_ONLY="${HOST_ONLY#http://}"
HOST_ONLY="${HOST_ONLY%%/*}"

echo ""
echo "==> Post-Deploy Checklist:"
echo "  1. Firebase Auth -> Authentication -> Settings -> Authorized domains: add '${HOST_ONLY}'"
echo '  2. Verify GCP Billing Budget alerts ($1 at 50%/90%/100% and $5 cap awareness) in docs/DEPLOY.md'
echo "  3. Open ${SERVICE_URL} in mobile landscape or desktop browser and test Google Sign-In + Etude 1"
