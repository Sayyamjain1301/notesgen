#!/usr/bin/env bash
set -e

echo "==> Checking prerequisites..."
command -v python3 >/dev/null 2>&1 || { echo "Python3 is required"; exit 1; }
command -v npm >/dev/null 2>&1 || { echo "npm (Node.js) is required"; exit 1; }

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
API_DIR="$ROOT_DIR/apps/api"
WEB_DIR="$ROOT_DIR/apps/web"

echo "==> Setting up backend (FastAPI) virtualenv..."
python3 -m venv "$API_DIR/.venv"
source "$API_DIR/.venv/bin/activate"
pip install --upgrade pip

echo "==> Installing backend dependencies..."
pip install -r "$API_DIR/requirements.txt"

# Ensure .env exists with defaults
if [ ! -f "$API_DIR/.env" ]; then
  cat > "$API_DIR/.env" <<EOF
OPENAI_API_KEY=your_openai_key_here
MODEL=gpt-4o-mini
USE_LOCAL=1
# AWS_REGION=ap-south-1
# AWS_S3_RAW_BUCKET=notesgen-raw
# AWS_S3_OUT_BUCKET=notesgen-out
EOF
  echo "Created apps/api/.env (please edit your OPENAI_API_KEY)"
fi

echo "==> Booting backend on :8000..."
# Run backend in background
( cd "$API_DIR" && \
  source "$API_DIR/.venv/bin/activate" && \
  uvicorn main:app --host 0.0.0.0 --port 8000 --reload ) &
API_PID=$!

echo "==> Installing frontend dependencies..."
cd "$WEB_DIR"
npm install

echo "==> Starting frontend on :3000..."
npm run dev &
WEB_PID=$!

cleanup() {
  echo ""
  echo "==> Shutting down..."
  kill $API_PID $WEB_PID 2>/dev/null || true
}
trap cleanup EXIT

echo ""
echo "All set!"
echo "Frontend: http://localhost:3000"
echo "Backend:  http://localhost:8000/docs"
echo ""
wait
