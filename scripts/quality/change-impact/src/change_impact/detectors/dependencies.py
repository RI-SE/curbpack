from __future__ import annotations

from typing import Any, Sequence

from ._common import FileDiffProto, path_basename, path_dirname
from ._dep_csproj import analyse_csproj
from ._dep_lockfiles import analyse_package_lock_json, analyse_poetry_lock
from ._dep_npm import analyse_package_json
from ._dep_python import (
    REQ_TXT_RE,
    analyse_pipfile,
    analyse_pyproject_toml,
    analyse_requirements_txt,
)

NAMED_MANIFEST_FILES = frozenset(
    {
        "pyproject.toml",
        "Pipfile",
        "poetry.lock",
        "package.json",
        "package-lock.json",
        "npm-shrinkwrap.json",
        "Pipfile.lock",
    }
)


def _match_manifest_path(file_diff: FileDiffProto) -> str | None:
    for candidate in (file_diff.new_path, file_diff.old_path):
        if candidate is None:
            continue
        base = path_basename(candidate)
        if (
            base in NAMED_MANIFEST_FILES
            or REQ_TXT_RE.match(base)
            or base.lower().endswith(".csproj")
        ):
            return candidate
    return None


def detect_dependencies(
    diff: Sequence[FileDiffProto],
    sensitive_paths: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    del sensitive_paths
    findings: list[dict[str, Any]] = []

    changed_manifests_by_dir: dict[str, set[str]] = {}
    for file_diff in diff:
        eff = _match_manifest_path(file_diff)
        if eff is None:
            continue
        changed_manifests_by_dir.setdefault(path_dirname(eff), set()).add(
            path_basename(eff)
        )

    for file_diff in diff:
        eff = _match_manifest_path(file_diff)
        if eff is None:
            continue
        base = path_basename(eff)
        siblings = changed_manifests_by_dir.get(path_dirname(eff), set())

        if base == "pyproject.toml":
            findings.extend(analyse_pyproject_toml(file_diff))
        elif REQ_TXT_RE.match(base):
            findings.extend(analyse_requirements_txt(file_diff, base))
        elif base == "Pipfile":
            findings.extend(analyse_pipfile(file_diff))
        elif base == "poetry.lock":
            findings.extend(
                analyse_poetry_lock(
                    file_diff,
                    has_companion_manifest=("pyproject.toml" in siblings),
                )
            )
        elif base == "package.json":
            findings.extend(analyse_package_json(file_diff))
        elif base in ("package-lock.json", "npm-shrinkwrap.json"):
            findings.extend(
                analyse_package_lock_json(
                    file_diff,
                    has_companion_manifest=("package.json" in siblings),
                )
            )
        elif base == "Pipfile.lock":
            findings.extend(
                analyse_package_lock_json(
                    file_diff,
                    has_companion_manifest=("Pipfile" in siblings),
                )
            )
        elif base.lower().endswith(".csproj"):
            findings.extend(analyse_csproj(file_diff, base))

    return findings
