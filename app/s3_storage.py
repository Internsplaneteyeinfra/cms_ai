from __future__ import annotations

import base64
import uuid
from typing import TYPE_CHECKING

import boto3
from botocore.exceptions import BotoCoreError, ClientError

if TYPE_CHECKING:
    from .config import Settings


class StorageError(Exception):
    pass


def s3_configured(settings: Settings) -> bool:
    return bool(
        settings.aws_access_key_id
        and settings.aws_secret_access_key
        and settings.aws_storage_bucket_name
    )


def upload_images(
    settings: Settings,
    *,
    raw_images: list[tuple[str, bytes]],
    user_id: int | None,
    project_id: int | None,
    task_id: int | None,
) -> list[str]:
    if not s3_configured(settings):
        raise StorageError("S3 is not configured on AI gateway")

    prefix = settings.aws_s3_prefix.strip("/")
    uid = user_id or 0
    pid = project_id or 0
    tid = task_id or 0
    folder = f"{prefix}/users/{uid}/projects/{pid}/tasks/{tid}/{uuid.uuid4().hex}"

    client = boto3.client(
        "s3",
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
        region_name=settings.aws_s3_region_name,
    )
    bucket = settings.aws_storage_bucket_name
    keys: list[str] = []
    for idx, (mime, data) in enumerate(raw_images, start=1):
        ext = "jpg" if "jpeg" in mime else mime.split("/")[-1][:8] or "bin"
        key = f"{folder}/img_{idx}.{ext}"
        try:
            client.put_object(
                Bucket=bucket,
                Key=key,
                Body=data,
                ContentType=mime,
            )
        except (BotoCoreError, ClientError) as exc:
            raise StorageError(f"S3 upload failed: {exc}") from exc
        keys.append(key)
    return keys


def decode_image(part) -> tuple[str, bytes]:
    from .schemas import ImagePart

    if isinstance(part, ImagePart):
        mime = part.mime_type
        b64 = part.data_base64
    else:
        mime = part.get("mime_type", "image/jpeg")
        b64 = part["data_base64"]
    try:
        raw = base64.b64decode(b64, validate=False)
    except Exception as exc:
        raise ValueError("Invalid base64 image data") from exc
    return mime, raw