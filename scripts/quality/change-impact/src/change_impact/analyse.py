from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from typing import Any, Optional

from .diff_parser import parse_diff
from .models import BASE_LIMITATIONS, FileDiff, SCHEMA_VERSION, SEVERITY_RANK

DetectorFn = Callable[[list[FileDiff], Any], list[dict[str, Any]]]
SourceLoader = Callable[[str, str], Optional[str]]

DETECTORS: tuple[DetectorFn, ...] | None = None


def _resolve_detectors() -> tuple[DetectorFn, ...]:
    if DETECTORS is not None:
        return tuple(DETECTORS)
    from .detectors import DETECTORS as loaded_detectors

    return tuple(loaded_detectors)


def _detector_name(detector: object) -> str:
    name = getattr(detector, "__name__", None) or getattr(detector, "detector_id", None)
    return str(name) if name else repr(detector)


def _default_source(source: Mapping[str, Any] | None) -> dict[str, Any]:
    result: dict[str, Any] = {
        "type": "diff",
        "repository": None,
        "from": None,
        "to": None,
        "dirty": False,
        "commit": None,
    }
    if source is not None:
        result.update(source)
    return result


def _highest_severity(findings: list[dict[str, Any]]) -> str | None:
    best_rank = -1
    best_label: str | None = None
    for finding in findings:
        severity = finding.get("severity")
        if isinstance(severity, str):
            rank = SEVERITY_RANK.get(severity)
            if rank is not None and rank > best_rank:
                best_rank = rank
                best_label = severity
    return best_label


def _is_python_path(path: str | None) -> bool:
    return isinstance(path, str) and path.endswith(".py")


def _load_side_source(
    file_diff: FileDiff,
    side: str,
    path: str,
    source_loader: SourceLoader,
) -> str | None:
    try:
        loaded = source_loader(side, path)
    except Exception as exc:
        file_diff.limitations.append(
            f"Could not load {side} source for {path}: {exc}"
        )
        return None
    if loaded is not None and not isinstance(loaded, str):
        file_diff.limitations.append(
            f"Source loader returned invalid type for {side} source of {path}: "
            f"{type(loaded).__name__}"
        )
        return None
    return loaded


def _populate_python_sources(
    file_diffs: list[FileDiff],
    source_loader: SourceLoader,
) -> None:
    for file_diff in file_diffs:
        if file_diff.binary:
            continue
        if _is_python_path(file_diff.old_path):
            assert file_diff.old_path is not None
            file_diff.old_source = _load_side_source(
                file_diff, "old", file_diff.old_path, source_loader
            )
        if _is_python_path(file_diff.new_path):
            assert file_diff.new_path is not None
            file_diff.new_source = _load_side_source(
                file_diff, "new", file_diff.new_path, source_loader
            )


def analyse(
    text: str,
    source: Mapping[str, Any] | None = None,
    sensitive_paths: Iterable[str] | None = None,
    *,
    source_loader: SourceLoader | None = None,
) -> dict[str, Any]:
    """Parse a unified diff, run all detectors with error isolation, and return a schema 0.1.0 report."""
    if isinstance(sensitive_paths, (str, bytes)):
        raise TypeError("sensitive_paths must be an iterable of path strings, not a bare string")
    if source_loader is not None and not callable(source_loader):
        raise TypeError("source_loader must be callable or None")
    normalized_sensitive_paths: tuple[str, ...] | None = (
        tuple(sensitive_paths) if sensitive_paths is not None else None
    )

    file_diffs = parse_diff(text)
    if source_loader is not None:
        _populate_python_sources(file_diffs, source_loader)

    detectors = _resolve_detectors()

    findings: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    limitations: list[str] = list(BASE_LIMITATIONS)

    for file_diff in file_diffs:
        if file_diff.binary:
            label = file_diff.new_path or file_diff.old_path or "<unknown>"
            limitations.append(f"Binary file content was not inspected: {label}")

    for detector in detectors:
        name = _detector_name(detector)
        try:
            produced = detector(list(file_diffs), normalized_sensitive_paths)
            if not isinstance(produced, (list, tuple)):
                raise TypeError(
                    f"Detector returned {type(produced).__name__}, expected list of dicts"
                )
            validated: list[dict[str, Any]] = []
            for item in produced:
                if not isinstance(item, Mapping):
                    raise TypeError(
                        f"Detector finding has type {type(item).__name__}, expected dict"
                    )
                validated.append(dict(item))
            findings.extend(validated)
        except Exception as exc:
            error_msg = f"{type(exc).__name__}: {exc}"
            errors.append({"detector": name, "error": error_msg})
            limitations.append(f"Detector '{name}' failed: {error_msg}")

    seen_limitations = set(limitations)
    for file_diff in file_diffs:
        for item in file_diff.limitations:
            if isinstance(item, str) and item and item not in seen_limitations:
                limitations.append(item)
                seen_limitations.add(item)

    return {
        "schema_version": SCHEMA_VERSION,
        "source": _default_source(source),
        "summary": {
            "files_changed": len(file_diffs),
            "findings": len(findings),
            "highest_severity": _highest_severity(findings),
        },
        "findings": findings,
        "limitations": limitations,
        "errors": errors,
    }
