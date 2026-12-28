"""Primary storage backend: SQLite via SQLAlchemy.

Zero-config — the file is created on first use. Search is LIKE-based;
swap to FTS5 or to the qdrant backend when you outgrow it.
"""

from __future__ import annotations

import asyncio
import json
from datetime import datetime
from pathlib import Path

from sqlalchemy import (
    Column,
    DateTime,
    String,
    Text,
    create_engine,
    select,
)
from sqlalchemy.orm import DeclarativeBase, Session

from .base import Digest


class _Base(DeclarativeBase):
    pass


class _DigestRow(_Base):
    __tablename__ = "digests"
    email_id = Column(String, primary_key=True)
    sender = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    received_at = Column(DateTime, nullable=False)
    summary = Column(Text, nullable=False)
    key_points_json = Column(Text, nullable=False, default="[]")
    link_summaries_json = Column(Text, nullable=False, default="[]")
    raw_email_excerpt = Column(Text, nullable=False, default="")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)


def _to_row(d: Digest) -> _DigestRow:
    return _DigestRow(
        email_id=d.email_id,
        sender=d.sender,
        subject=d.subject,
        received_at=d.received_at,
        summary=d.summary,
        key_points_json=json.dumps(d.key_points),
        link_summaries_json=json.dumps(d.link_summaries),
        raw_email_excerpt=d.raw_email_excerpt,
        created_at=d.created_at,
    )


def _from_row(r: _DigestRow) -> Digest:
    return Digest(
        email_id=r.email_id,
        sender=r.sender,
        subject=r.subject,
        received_at=r.received_at,
        summary=r.summary,
        key_points=json.loads(r.key_points_json),
        link_summaries=json.loads(r.link_summaries_json),
        raw_email_excerpt=r.raw_email_excerpt,
        created_at=r.created_at,
    )


class SqliteBackend:
    name = "sqlite"

    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self._engine = create_engine(f"sqlite:///{path}", future=True)
        _Base.metadata.create_all(self._engine)

    async def save_digest(self, digest: Digest) -> str:
        def _do():
            with Session(self._engine) as s:
                s.merge(_to_row(digest))
                s.commit()
                return digest.email_id

        return await asyncio.to_thread(_do)

    async def get_digest(self, email_id: str) -> Digest | None:
        def _do():
            with Session(self._engine) as s:
                row = s.get(_DigestRow, email_id)
                return _from_row(row) if row else None

        return await asyncio.to_thread(_do)

    async def list_digests(self, limit: int = 50) -> list[Digest]:
        def _do():
            with Session(self._engine) as s:
                rows = s.scalars(
                    select(_DigestRow).order_by(_DigestRow.received_at.desc()).limit(limit)
                ).all()
                return [_from_row(r) for r in rows]

        return await asyncio.to_thread(_do)

    async def search_digests(self, query: str, limit: int = 20) -> list[Digest]:


        def _do():
            with Session(self._engine) as s:
                rows = s.scalars(
                    select(_DigestRow)
                    .where(
                        (_DigestRow.summary.contains(query, autoescape=True))
                        | (_DigestRow.subject.contains(query, autoescape=True))
                        | (_DigestRow.raw_email_excerpt.contains(query, autoescape=True))
                    )
                    .order_by(_DigestRow.received_at.desc())
                    .limit(limit)
                ).all()
                return [_from_row(r) for r in rows]

        return await asyncio.to_thread(_do)
