"""CurbpackConfig: one saved document, current version only.

Normative page: docs/reference/packs2.md section 2.3. The acceptance authority
is validate_curbpack_config in common/validate.py: the class accepts a dict that
validator accepts and rejects a dict that validator rejects. A config has no
signed block, so sealed is vacuous and is_signed() is always False.
"""

from __future__ import annotations

from typing import ClassVar, Optional

from common.store import PRODUCTION_FORMAT_STEPS
from common.validate import validate_curbpack_config

from .base import Document


class CurbpackConfig(Document):
    """The .curbpack config document. Fields mirror CURBPACK_CONFIG_FIELDS."""

    format_steps: ClassVar[tuple] = PRODUCTION_FORMAT_STEPS

    packs: list
    search_hints: dict
    packs_dir: str
    claims_dir: str
    results_dir: str
    reports_dir: str
    namespace_base: str
    exclude_requirements: Optional[list] = None
    requirements: Optional[list] = None
    check_configs: Optional[list] = None
    format_version: Optional[int] = None

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        """validate_curbpack_config runs the field checks and the format gate."""
        return validate_curbpack_config(raw)