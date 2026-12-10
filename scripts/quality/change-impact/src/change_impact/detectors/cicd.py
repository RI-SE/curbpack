from __future__ import annotations

from typing import Any, Sequence

from ._common import (
    FileDiffProto,
    classify_match_action,
    collect_changed_line_evidence,
    make_finding,
    match_glob,
    normalize_match_path,
)

CICD_PATH_PATTERNS: tuple[tuple[str, str], ...] = (
    (".github/workflows/**", "GitHub Actions workflow"),
    (".github/actions/**", "GitHub Actions composite action"),
    (".gitlab-ci.yml", "GitLab CI pipeline"),
    (".gitlab-ci.yaml", "GitLab CI pipeline"),
    ("azure-pipelines.yml", "Azure Pipelines configuration"),
    ("azure-pipelines.yaml", "Azure Pipelines configuration"),
    (".azure-pipelines/*.yml", "Azure Pipelines configuration"),
    (".azure-pipelines/*.yaml", "Azure Pipelines configuration"),
    ("Jenkinsfile", "Jenkins pipeline"),
    ("Jenkinsfile.*", "Jenkins pipeline"),
    (".circleci/config.yml", "CircleCI configuration"),
    (".circleci/config.yaml", "CircleCI configuration"),
    (".travis.yml", "Travis CI configuration"),
    ("bitbucket-pipelines.yml", "Bitbucket Pipelines configuration"),
    (".buildkite/pipeline.yml", "Buildkite pipeline"),
    (".buildkite/pipeline.yaml", "Buildkite pipeline"),
)


def _match_cicd_label(path: str | None) -> str | None:
    if path is None:
        return None
    norm = normalize_match_path(path)
    for pattern, label in CICD_PATH_PATTERNS:
        if "/" in pattern:
            if match_glob(norm, pattern):
                return label
        else:
            # Match exact root-level or basename for named CI files like Jenkinsfile,
            # while requiring dotfiles like .gitlab-ci.yml to match basename exactly.
            if match_glob(norm, pattern):
                return label
    return None


def detect_cicd(
    diff: Sequence[FileDiffProto],
    sensitive_paths: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    del sensitive_paths
    findings: list[dict[str, Any]] = []

    for file_diff in diff:
        old_label = _match_cicd_label(file_diff.old_path)
        new_label = _match_cicd_label(file_diff.new_path)
        if old_label is None and new_label is None:
            continue

        action, preferred_side = classify_match_action(
            file_diff, old_label is not None, new_label is not None
        )
        label = new_label if preferred_side == "new" and new_label else (old_label or new_label or "CI/CD configuration")

        if action == "added":
            finding_id = "cicd-config-added"
            title = "CI/CD configuration added"
            if file_diff.old_path is not None and file_diff.new_path is not None:
                detail = (
                    f"{label} added via rename from '{file_diff.old_path}' "
                    f"to '{file_diff.new_path}'"
                )
            else:
                detail = f"{label} file was added"
        elif action == "deleted":
            finding_id = "cicd-config-deleted"
            title = "CI/CD configuration deleted"
            if file_diff.old_path is not None and file_diff.new_path is not None:
                detail = (
                    f"{label} removed from CI/CD path via rename from "
                    f"'{file_diff.old_path}' to '{file_diff.new_path}'"
                )
            else:
                detail = f"{label} file was deleted"
        else:
            finding_id = "cicd-config-modified"
            title = "CI/CD configuration modified"
            if (
                file_diff.old_path is not None
                and file_diff.new_path is not None
                and file_diff.old_path != file_diff.new_path
            ):
                detail = (
                    f"{label} renamed from '{file_diff.old_path}' "
                    f"to '{file_diff.new_path}'"
                )
            else:
                detail = f"{label} was modified"

        evidence = collect_changed_line_evidence(
            file_diff, detail, preferred_side=preferred_side
        )
        findings.append(
            make_finding(
                finding_id=finding_id,
                category="delivery",
                severity="high",
                detection="deterministic",
                title=title,
                evidence=evidence,
                possible_impacts=[
                    "build, test, or release pipeline behavior may have changed",
                    "build or release controls and credential handling may require reassessment",
                ],
                suggested_checks=[
                    "pipeline-configuration-review",
                    "build-and-release-control-check",
                ],
            )
        )

    return findings
