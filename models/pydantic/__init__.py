"""The eight saved-document models, current version only.

One class per saved document. Each class owns the upgrade functions for its
stored versions, loads a document with from_file or from_json, and reports a
signed document with is_signed(). The load path never writes the file.
"""

from .base import Document
from .claim import Claim
from .curbpack import CurbpackConfig
from .studio import CurbpackStudioConfig
from .pack import Pack
from .remedy_report import RemedyReport
from .requirement import Requirement
from .review_items import ReviewItems
from .review_report import ReviewReport
from .run_result import RunResult

__all__ = [
    "Claim",
    "CurbpackConfig",
    "CurbpackStudioConfig",
    "Document",
    "Pack",
    "RemedyReport",
    "Requirement",
    "ReviewItems",
    "ReviewReport",
    "RunResult",
]