# NotesGen (AI Notes Generator — AI + Cloud)

One-command starter for a full-stack project:
- **Frontend:** Next.js (upload PDF, trigger summarization, view notes)
- **Backend:** FastAPI (PDF text extraction + OpenAI summarization)
- **Cloud-ready:** S3/DynamoDB stubs & ENV flags to move to AWS later

## Quick Start

1) Ensure you have **Python 3.10+**, **Node 18+**, and **npm** installed.
2) Set your OpenAI key in `apps/api/.env`:
```
OPENAI_API_KEY=sk-...
MODEL=gpt-4o-mini
USE_LOCAL=1
```

Optional AWS (when you are ready):
```
USE_LOCAL=0
AWS_REGION=ap-south-1
AWS_S3_RAW_BUCKET=notesgen-raw
AWS_S3_OUT_BUCKET=notesgen-out
```

3) Run the whole stack with one command:
```
bash run.sh
```
- Frontend: http://localhost:3000
- Backend:  http://localhost:8000/docs

## What it does (MVP)
- Upload a PDF (≤20MB)
- Extract text (server-side)
- Summarize into **Key Points**, **Definitions**, **Five‑mark answers**
- Save JSON per file
- View summary

## Project Structure
```
notesgen/
  apps/
    api/   # FastAPI backend
    web/   # Next.js frontend
  run.sh   # one command to start everything
```

## Next Steps (Cloud)
- Switch `USE_LOCAL` to 0 and set S3 bucket envs
- Replace local file DB with DynamoDB (schema-ready stubs included)
- Deploy API to AWS Lambda + API Gateway
- Serve web via CloudFront/Vercel
