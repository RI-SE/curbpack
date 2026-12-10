from __future__ import annotations

from typing import Any, Sequence

from ._common import (
    FileDiffProto,
    classify_match_action,
    collect_changed_line_evidence,
    make_finding,
    match_glob,
    normalize_match_path,
    path_basename,
)

CONTAINER_PATTERNS: tuple[str, ...] = (
    "Dockerfile",
    "Dockerfile.*",
    "*.Dockerfile",
    "Containerfile",
    "Containerfile.*",
    "docker-compose.yml",
    "docker-compose.yaml",
    "docker-compose.*.yml",
    "docker-compose.*.yaml",
    "compose.yml",
    "compose.yaml",
    "compose.*.yml",
    "compose.*.yaml",
)

HELM_EXACT_PATTERNS: tuple[str, ...] = (
    "Chart.yaml",
    "Chart.yml",
    "Chart.lock",
    "helmfile.yaml",
    "helmfile.yml",
)

HELM_DIR_PATTERNS: tuple[str, ...] = (
    "charts/**/*.yaml",
    "charts/**/*.yml",
    "charts/**/*.tpl",
    "helm/**/*.yaml",
    "helm/**/*.yml",
    "helm/**/*.tpl",
    "**/charts/**/*.yaml",
    "**/charts/**/*.yml",
    "**/charts/**/*.tpl",
    "**/helm/**/*.yaml",
    "**/helm/**/*.yml",
    "**/helm/**/*.tpl",
)

KUBERNETES_PATTERNS: tuple[str, ...] = (
    "kustomization.yaml",
    "kustomization.yml",
    "k8s/**/*.yaml",
    "k8s/**/*.yml",
    "k8s/**/*.json",
    "**/k8s/**/*.yaml",
    "**/k8s/**/*.yml",
    "**/k8s/**/*.json",
    "kubernetes/**/*.yaml",
    "kubernetes/**/*.yml",
    "kubernetes/**/*.json",
    "**/kubernetes/**/*.yaml",
    "**/kubernetes/**/*.yml",
    "**/kubernetes/**/*.json",
    "kube/**/*.yaml",
    "kube/**/*.yml",
    "**/kube/**/*.yaml",
    "**/kube/**/*.yml",
    "kustomize/**/*.yaml",
    "kustomize/**/*.yml",
    "**/kustomize/**/*.yaml",
    "**/kustomize/**/*.yml",
)

DEPLOY_MANIFEST_PATTERNS: tuple[str, ...] = (
    "deploy/**/*.yaml",
    "deploy/**/*.yml",
    "deploy/**/*.json",
    "**/deploy/**/*.yaml",
    "**/deploy/**/*.yml",
    "deployment/**/*.yaml",
    "deployment/**/*.yml",
    "deployment/**/*.json",
    "deployments/**/*.yaml",
    "deployments/**/*.yml",
    "deployments/**/*.json",
    "manifests/**/*.yaml",
    "manifests/**/*.yml",
    "manifests/**/*.json",
    "**/manifests/**/*.yaml",
    "**/manifests/**/*.yml",
    "infra/**/*.yaml",
    "infra/**/*.yml",
    "infrastructure/**/*.yaml",
    "infrastructure/**/*.yml",
    "ops/**/*.yaml",
    "ops/**/*.yml",
    "Procfile",
    "fly.toml",
    "serverless.yml",
    "serverless.yaml",
)

INFRA_PATTERNS: tuple[str, ...] = (
    "*.tf",
    "*.tfvars",
)

DEPLOY_SCRIPT_PATTERNS: tuple[str, ...] = (
    "deploy/**/*.sh",
    "deploy/**/*.bash",
    "deploy/**/*.ps1",
    "deploy/**/*.py",
    "deployment/**/*.sh",
    "deployment/**/*.bash",
    "deployment/**/*.ps1",
    "deployments/**/*.sh",
    "deployments/**/*.bash",
    "deployments/**/*.ps1",
    "scripts/deploy/**/*.sh",
    "scripts/deploy/**/*.bash",
    "scripts/deploy/**/*.ps1",
    "scripts/deploy/**/*.py",
    "scripts/release/**/*.sh",
    "scripts/release/**/*.bash",
    "scripts/release/**/*.ps1",
    "scripts/release/**/*.py",
    "infra/**/*.sh",
    "ops/**/*.sh",
)


def _match_deployment_kind(path: str | None) -> tuple[str, str] | None:
    if path is None:
        return None
    norm = normalize_match_path(path)
    # Never classify CI/CD workflow files as deployment manifests.
    if norm.startswith(".github/"):
        return None

    base = path_basename(norm)
    for pattern in CONTAINER_PATTERNS:
        if match_glob(base, pattern):
            return ("container", "Container configuration")

    for pattern in HELM_EXACT_PATTERNS:
        if match_glob(base, pattern):
            return ("helm", "Helm chart configuration")
    for pattern in HELM_DIR_PATTERNS:
        if match_glob(norm, pattern):
            return ("helm", "Helm chart configuration")

    for pattern in KUBERNETES_PATTERNS:
        if match_glob(norm, pattern):
            return ("kubernetes", "Kubernetes manifest")

    for pattern in INFRA_PATTERNS:
        if match_glob(norm, pattern):
            return ("infrastructure", "Infrastructure configuration")

    for pattern in DEPLOY_MANIFEST_PATTERNS:
        if match_glob(norm, pattern):
            return ("deployment-manifest", "Deployment manifest")

    for pattern in DEPLOY_SCRIPT_PATTERNS:
        if match_glob(norm, pattern):
            return ("deployment-script", "Deployment script")

    return None


def _checks_for_kind(kind: str) -> list[str]:
    if kind == "container":
        return ["deployment-configuration-review", "container-hardening-check"]
    if kind in ("kubernetes", "helm"):
        return [
            "deployment-configuration-review",
            "kubernetes-manifest-review",
        ]
    return ["deployment-configuration-review", "infrastructure-configuration-review"]


def detect_deployment(
    diff: Sequence[FileDiffProto],
    sensitive_paths: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    del sensitive_paths
    findings: list[dict[str, Any]] = []

    for file_diff in diff:
        old_match = _match_deployment_kind(file_diff.old_path)
        new_match = _match_deployment_kind(file_diff.new_path)
        if old_match is None and new_match is None:
            continue

        action, preferred_side = classify_match_action(
            file_diff, old_match is not None, new_match is not None
        )
        kind, label = (
            new_match
            if preferred_side == "new" and new_match is not None
            else (old_match or new_match or ("deployment-manifest", "Deployment configuration"))
        )

        if action == "added":
            finding_id = "deployment-config-added"
            title = f"{label} added"
            detail = f"{label} was added"
        elif action == "deleted":
            finding_id = "deployment-config-deleted"
            title = f"{label} deleted"
            detail = f"{label} was deleted"
        else:
            finding_id = "deployment-config-modified"
            title = f"{label} modified"
            detail = f"{label} was modified"

        evidence = collect_changed_line_evidence(
            file_diff, detail, preferred_side=preferred_side
        )
        findings.append(
            make_finding(
                finding_id=finding_id,
                category="deployment",
                severity="high",
                detection="deterministic",
                title=title,
                evidence=evidence,
                possible_impacts=[
                    "runtime environment, container image, or deployment topology may have changed",
                    "service exposure, resource isolation, or privilege boundaries may require reassessment",
                ],
                suggested_checks=_checks_for_kind(kind),
            )
        )

    return findings
