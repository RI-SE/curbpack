from __future__ import annotations

from typing import Any, Protocol, Sequence

from ._common import FileDiffProto
from .cicd import detect_cicd
from .dependencies import detect_dependencies
from .deployment import detect_deployment
from .functional_dependencies import detect_functional_dependencies
from .security_config import detect_security_config
from .sensitive_areas import detect_sensitive_areas
from .tests import detect_tests


class DetectorFunc(Protocol):
    def __call__(
        self,
        diff: Sequence[FileDiffProto],
        sensitive_paths: Sequence[str] | None = None,
    ) -> list[dict[str, Any]]: ...


DETECTORS: tuple[DetectorFunc, ...] = (
    detect_dependencies,
    detect_cicd,
    detect_deployment,
    detect_security_config,
    detect_tests,
    detect_sensitive_areas,
    detect_functional_dependencies,
)

__all__ = [
    "DETECTORS",
    "DetectorFunc",
    "detect_dependencies",
    "detect_cicd",
    "detect_deployment",
    "detect_security_config",
    "detect_tests",
    "detect_sensitive_areas",
    "detect_functional_dependencies",
]
