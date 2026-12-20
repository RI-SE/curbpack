"""ReviewItems: one saved document, current version only.

Normative page: docs/reference/studio-internal.md "review_items.json". The
acceptance authority is the review items reader in the tree, read_review_items
in studio/review/impl/items.py: it accepts any dict whose "items" is a list, so
the class is permissive about keys. A strict class would reject dicts that
reader accepts, and the class must accept a dict the validator accepts.
"""

from __future__ import annotations

from typing import Any, ClassVar, Optional

from pydantic import ConfigDict

from common.store import PRODUCTION_FORMAT_STEPS
from common.validate import validate_format_version

from .base import Document


class ReviewItems(Document):
    """The review items document. Fields mirror the documented keys; unknown keys are kept."""

    model_config = ConfigDict(strict=True, extra="allow", validate_assignment=True)

    format_steps: ClassVar[tuple] = PRODUCTION_FORMAT_STEPS

    items: Optional[Any] = None
    notes: Optional[Any] = None
    signed: Optional[Any] = None
    format_version: Optional[int] = None
    remedy: Optional[Any] = None
    remedy_notes: Optional[Any] = None
    remedy_locked: Optional[Any] = None
    remedy_revoked: Optional[Any] = None
    outside: Optional[Any] = None
    projected_runs: Optional[Any] = None
    pending_outside: Optional[Any] = None
    studio_snapshot: Optional[Any] = None
    review_locked: Optional[Any] = None

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        """read_review_items requires "items" to be a list; the format gate runs; sealed adds the seal gate."""
        if not (isinstance(raw, dict) and isinstance(raw.get("items"), list)):
            raise ValueError("review_items: field items: expected a list")
        validate_format_version(raw, "review_items")
        cls._require_seal(raw, sealed, "review_items")
        return raw