from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class ImagePart(BaseModel):
    mime_type: str = "image/jpeg"
    data_base64: str = Field(min_length=8)

    @field_validator("mime_type")
    @classmethod
    def image_mime(cls, v: str) -> str:
        v = (v or "image/jpeg").strip().lower()
        if not v.startswith("image/"):
            raise ValueError("mime_type must be an image type")
        return v


class SiteTaskContext(BaseModel):
    task_name: str
    task_description: str = ""
    previous_progress: float = Field(default=0, ge=0, le=100)
    project_name: str = ""
    project_id: int | None = None
    task_id: int | None = None


class AnalyzeRequest(BaseModel):
    mode: Literal["custom", "site_task"] = "site_task"
    prompt: str | None = None
    site_task: SiteTaskContext | None = None
    images: list[ImagePart] = Field(default_factory=list, max_length=6)
    store: bool = False
    client_ref: str | None = None

    @field_validator("images")
    @classmethod
    def at_least_one_image(cls, v: list[ImagePart]) -> list[ImagePart]:
        if not v:
            raise ValueError("At least one image is required")
        return v


class StoredArtifacts(BaseModel):
    record_id: int
    image_keys: list[str]


class AnalyzeResponse(BaseModel):
    id: str
    analysis: dict[str, Any]
    stored: StoredArtifacts | None = None