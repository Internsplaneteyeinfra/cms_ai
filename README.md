# CMS AI Gateway (FastAPI)

Holds the **Gemini API key on the server**. Mobile APK / Flutter web call this service with the **same JWT** issued by Django CMS (`POST /api/token/`).

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness + config flags |
| POST | `/v1/analyze` | Run analysis (requires `Authorization: Bearer <access>`) |

### POST `/v1/analyze`

**Site task mode** (matches Flutter `AiService`):

```json
{
  "mode": "site_task",
  "store": true,
  "client_ref": "optional-idempotency-uuid",
  "site_task": {
    "task_name": "Excavation",
    "task_description": "...",
    "previous_progress": 40,
    "project_name": "Planeteye",
    "project_id": 19,
    "task_id": 101
  },
  "images": [
    { "mime_type": "image/jpeg", "data_base64": "..." }
  ]
}
```

**Custom prompt:**

```json
{
  "mode": "custom",
  "prompt": "Your instructions…",
  "images": [{ "mime_type": "image/jpeg", "data_base64": "..." }],
  "store": false
}
```

**Response:**

```json
{
  "id": "uuid",
  "analysis": { "progress_percent": 75, "summary": "...", "quantities": [] },
  "stored": { "record_id": 1, "image_keys": ["ai-evidence/users/…"] }
}
```

- Every call persists **analysis JSON** to the gateway DB (`analysis_records`).
- `store: true` also uploads raw images to **S3** (requires AWS env vars).

## Setup

```powershell
cd ai_gateway
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Edit .env — set GEMINI_API_KEY and DJANGO_API_BASE_URL
mkdir data -ErrorAction SilentlyContinue
python -m app.main
```

Service listens on **http://0.0.0.0:8010** by default.

## Flutter build

No Gemini key in the APK:

```powershell
cd cms_full
flutter build apk --dart-define=API_BASE_URL=https://your-django-host `
  --dart-define=AI_GATEWAY_URL=https://your-ai-gateway-host
```

For local dev:

```powershell
flutter run -d chrome --dart-define=AI_GATEWAY_URL=http://127.0.0.1:8010 `
  --dart-define=API_BASE_URL=http://127.0.0.1:8009
```

## Railway deploy

1. Create a new Railway project from this GitHub repo: `Internsplaneteyeinfra/cms_ai`.
2. Set environment variables (Variables tab):

| Variable | Example |
|----------|---------|
| `GEMINI_API_KEY` | your Gemini key |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` |
| `DJANGO_API_BASE_URL` | `https://solar-backend-production-e9a8053f.up.railway.app` (no trailing slash) |
| `DATABASE_URL` | optional; defaults to SQLite (ephemeral on Railway) |

3. Deploy. Health check: `GET https://<your-railway-url>/health`
4. Point Flutter at the Railway URL:

```powershell
flutter run -d chrome --dart-define=AI_GATEWAY_URL=https://<your-railway-url>
```

Start command (already in `railway.toml` / `Procfile`):

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

## Production notes

- Put the gateway behind HTTPS (Railway provides this).
- Prefer Postgres on Railway for a durable `DATABASE_URL`.
- Restrict CORS `allow_origins` to your app domains when ready.
- Optionally forward analysis to Django `POST /api/detect/json/` from the gateway after success.