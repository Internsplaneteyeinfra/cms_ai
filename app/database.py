from __future__ import annotations

import json
from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from .config import get_settings


class Base(DeclarativeBase):
    pass


class AnalysisRecord(Base):
    __tablename__ = "analysis_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    public_id: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    username: Mapped[str] = mapped_column(String(150), default="")
    mode: Mapped[str] = mapped_column(String(32), default="site_task")
    project_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    task_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    client_ref: Mapped[str | None] = mapped_column(String(64), nullable=True)
    prompt_excerpt: Mapped[str] = mapped_column(String(500), default="")
    result_json: Mapped[str] = mapped_column(Text)
    image_keys_json: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )


def _engine():
    return create_async_engine(get_settings().database_url, echo=False)


engine = _engine()
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def save_analysis(
    *,
    public_id: str,
    user: dict,
    mode: str,
    project_id: int | None,
    task_id: int | None,
    client_ref: str | None,
    prompt: str,
    analysis: dict,
    image_keys: list[str],
) -> int:
    row = AnalysisRecord(
        public_id=public_id,
        user_id=user.get("id"),
        username=str(user.get("username") or ""),
        mode=mode,
        project_id=project_id,
        task_id=task_id,
        client_ref=client_ref,
        prompt_excerpt=(prompt[:497] + "…") if len(prompt) > 500 else prompt,
        result_json=json.dumps(analysis, ensure_ascii=False),
        image_keys_json=json.dumps(image_keys),
    )
    async with SessionLocal() as session:
        session.add(row)
        await session.commit()
        await session.refresh(row)
        return row.id