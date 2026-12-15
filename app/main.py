from __future__ import annotations

import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .auth import require_user
from .config import get_settings
from .database import init_db, save_analysis
from .gemini_client import GeminiError, run_gemini
from .schemas import AnalyzeRequest, AnalyzeResponse, StoredArtifacts
from .site_task_schema import SITE_TASK_RESPONSE_SCHEMA, build_site_task_prompt
from .s3_storage import StorageError, decode_image, s3_configured, upload_images


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="CMS AI Gateway",
    description="Server-side Gemini analysis for mobile/web — key never shipped in APK.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    settings = get_settings()
    return {
        "status": "ok",
        "gemini_configured": bool(settings.gemini_api_key),
        "s3_configured": s3_configured(settings),
        "django_api": settings.django_api_base_url,
    }


def _resolve_prompt(body: AnalyzeRequest) -> tuple[str, dict | None, int | None, int | None]:
    if body.mode == "custom":
        if not (body.prompt or "").strip():
            raise HTTPException(400, "prompt is required when mode=custom")
        return body.prompt.strip(), None, None, None

    ctx = body.site_task
    if ctx is None:
        raise HTTPException(400, "site_task is required when mode=site_task")
    prompt = build_site_task_prompt(
        task_name=ctx.task_name,
        task_description=ctx.task_description,
        previous_progress=ctx.previous_progress,
        project_name=ctx.project_name,
        image_count=len(body.images),
    )
    return prompt, SITE_TASK_RESPONSE_SCHEMA, ctx.project_id, ctx.task_id


@app.post("/v1/analyze", response_model=AnalyzeResponse)
async def analyze(
    body: AnalyzeRequest,
    user: dict = Depends(require_user),
):
    settings = get_settings()
    if len(body.images) > settings.max_images:
        raise HTTPException(400, f"At most {settings.max_images} images allowed")

    decoded: list[tuple[str, bytes]] = []
    for img in body.images:
        try:
            mime, raw = decode_image(img)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        if len(raw) > settings.max_image_bytes:
            raise HTTPException(400, "Each image must be 10 MB or smaller")
        decoded.append((mime, raw))

    prompt, schema, project_id, task_id = _resolve_prompt(body)

    try:
        analysis, _raw = await run_gemini(
            settings,
            prompt=prompt,
            images=decoded,
            response_schema=schema,
        )
    except GeminiError as exc:
        raise HTTPException(exc.status_code, str(exc)) from exc

    public_id = str(uuid.uuid4())
    stored: StoredArtifacts | None = None

    keys: list[str] = []
    if body.store and s3_configured(settings):
        try:
            keys = upload_images(
                settings,
                raw_images=decoded,
                user_id=user.get("id"),
                project_id=project_id,
                task_id=task_id,
            )
        except StorageError as exc:
            raise HTTPException(503, str(exc)) from exc

    record_id = await save_analysis(
        public_id=public_id,
        user=user,
        mode=body.mode,
        project_id=project_id,
        task_id=task_id,
        client_ref=body.client_ref,
        prompt=prompt,
        analysis=analysis,
        image_keys=keys,
    )
    if keys:
        stored = StoredArtifacts(record_id=record_id, image_keys=keys)

    return AnalyzeResponse(id=public_id, analysis=analysis, stored=stored)


def run():
    import os

    import uvicorn

    s = get_settings()
    # Railway / cloud hosts inject PORT; local default stays in settings.
    port = int(os.environ.get("PORT", s.port))
    uvicorn.run("app.main:app", host=s.host, port=port, reload=False)


if __name__ == "__main__":
    run()