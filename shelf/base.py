"""Storage backend protocol and shared digest record."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol


@dataclass
class Digest:
    """A stored, decomposed summary of an email and its linked content."""

    email_id: str
    sender: str
    subject: str
    received_at: datetime
    summary: str
    key_points: list[str] = field(default_factory=list)
    link_summaries: list[dict] = field(default_factory=list)  # {url, title, summary}
    raw_email_excerpt: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)


class StorageBackend(Protocol):
    name: str

    async def save_digest(self, digest: Digest) -> str: ...
    async def get_digest(self, email_id: str) -> Digest | None: ...
    async def list_digests(self, limit: int = 50) -> list[Digest]: ...
    async def search_digests(self, query: str, limit: int = 20) -> list[Digest]: ...
