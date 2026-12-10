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

# Each entry: (subcategory, human_label, glob_patterns, impacts, checks)
SECURITY_CONFIG_RULES: tuple[
    tuple[str, str, tuple[str, ...], list[str], list[str]], ...
] = (
    (
        "secret-scanning-config",
        "Secret scanning configuration",
        (
            ".gitleaks.toml",
            "gitleaks.toml",
            ".gitleaksignore",
            ".trufflehog.yml",
            ".trufflehog.yaml",
            "trufflehog.yml",
            "trufflehog.yaml",
            ".secrets.baseline",
            ".detect-secrets.cfg",
            ".gitallowed",
        ),
        [
            "secret detection coverage or allowlist rules may have changed",
            "automated secret-scanning controls may require reassessment",
        ],
        [
            "security-configuration-review",
            "secret-scanning-rule-review",
        ],
    ),
    (
        "scanner-config",
        "Security scanner configuration",
        (
            ".semgrep.yml",
            ".semgrep.yaml",
            ".semgrepignore",
            ".semgrep/**",
            ".bandit",
            ".bandit.yml",
            ".bandit.yaml",
            "bandit.yml",
            "bandit.yaml",
            "codeql-config.yml",
            "codeql-config.yaml",
            ".github/codeql/**",
            "trivy.yaml",
            "trivy.yml",
            ".trivyignore",
            ".snyk",
            "sonar-project.properties",
            "grype.yaml",
            ".grype.yaml",
            ".grype.yml",
            ".checkov.yml",
            ".checkov.yaml",
            "osv-scanner.toml",
        ),
        [
            "automated security analysis scope or suppression rules may have changed",
            "static or dependency scanning controls may require reassessment",
        ],
        [
            "security-configuration-review",
            "scanner-policy-review",
        ],
    ),
    (
        "security-policy",
        "Security or dependency policy configuration",
        (
            ".github/dependabot.yml",
            ".github/dependabot.yaml",
            "renovate.json",
            "renovate.json5",
            ".renovaterc",
            ".renovaterc.json",
            "SECURITY.md",
            ".github/SECURITY.md",
            ".well-known/security.txt",
            "security.txt",
            "CODEOWNERS",
            ".github/CODEOWNERS",
            "docs/CODEOWNERS",
            "deny.toml",
            ".npmrc",
            "pip.conf",
            ".pypirc",
        ),
        [
            "dependency update, review ownership, or security policy configuration may have changed",
            "supply-chain or governance controls may require reassessment",
        ],
        [
            "security-configuration-review",
            "governance-policy-review",
        ],
    ),
    (
        "auth-config",
        "Authentication/authorization configuration",
        (
            "rbac.yaml",
            "rbac.yml",
            "rbac.json",
            "**/rbac/*.yaml",
            "**/rbac/*.yml",
            "**/rbac/*.json",
            "casbin.conf",
            "auth.yaml",
            "auth.yml",
            "auth.json",
            "auth.toml",
            "auth.conf",
            "auth.ini",
            "oauth.yaml",
            "oauth.yml",
            "oauth.json",
            "oidc.yaml",
            "oidc.yml",
            "oidc.json",
            "keycloak.json",
            "realm-export.json",
            "acl.yaml",
            "acl.yml",
            "acl.json",
            "acl.conf",
            "iam.yaml",
            "iam.yml",
            "iam.json",
            "iam-policy.json",
            "cors.yaml",
            "cors.yml",
            "cors.json",
            "permissions.yaml",
            "permissions.yml",
            "permissions.json",
            "**/security/*.yaml",
            "**/security/*.yml",
            "**/security/*.json",
            "**/security/*.toml",
            "**/security/*.conf",
        ),
        [
            "authentication, authorization, or access-control configuration may have changed",
            "identity or permission boundaries may require reassessment",
        ],
        [
            "security-configuration-review",
            "access-control-review",
        ],
    ),
    (
        "network-policy",
        "Network policy configuration",
        (
            "network-policy.yaml",
            "network-policy.yml",
            "networkpolicy.yaml",
            "networkpolicy.yml",
            "network_policy.yaml",
            "network_policy.yml",
            "**/network-policies/*.yaml",
            "**/network-policies/*.yml",
            "**/networkpolicies/*.yaml",
            "**/networkpolicies/*.yml",
            "firewall.yaml",
            "firewall.yml",
            "firewall.json",
            "firewall.conf",
            "iptables.rules",
            "nftables.conf",
            "nginx.conf",
            "**/nginx/*.conf",
            "haproxy.cfg",
            "envoy.yaml",
            "envoy.yml",
            "traefik.yaml",
            "traefik.yml",
            "traefik.toml",
            "ingress.yaml",
            "ingress.yml",
            "csp.json",
            "csp.yaml",
            "csp.yml",
        ),
        [
            "network ingress, egress, proxy, or perimeter policy may have changed",
            "network boundary controls may require reassessment",
        ],
        [
            "security-configuration-review",
            "network-boundary-review",
        ],
    ),
)


def _match_security_config(
    path: str | None,
) -> tuple[str, str, list[str], list[str]] | None:
    if path is None:
        return None
    norm = normalize_match_path(path)
    for subcategory, label, patterns, impacts, checks in SECURITY_CONFIG_RULES:
        for pattern in patterns:
            if match_glob(norm, pattern):
                return (subcategory, label, impacts, checks)
    return None


def detect_security_config(
    diff: Sequence[FileDiffProto],
    sensitive_paths: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    del sensitive_paths
    findings: list[dict[str, Any]] = []

    for file_diff in diff:
        old_match = _match_security_config(file_diff.old_path)
        new_match = _match_security_config(file_diff.new_path)
        if old_match is None and new_match is None:
            continue

        action, preferred_side = classify_match_action(
            file_diff, old_match is not None, new_match is not None
        )
        chosen = (
            new_match
            if preferred_side == "new" and new_match is not None
            else (old_match or new_match)
        )
        assert chosen is not None
        _subcategory, label, impacts, checks = chosen

        if action == "added":
            finding_id = "security-config-added"
            title = f"{label} added"
            detail = f"{label} file was added"
        elif action == "deleted":
            finding_id = "security-config-deleted"
            title = f"{label} deleted"
            detail = f"{label} file was deleted"
        else:
            finding_id = "security-config-modified"
            title = f"{label} modified"
            detail = f"{label} was modified"

        evidence = collect_changed_line_evidence(
            file_diff, detail, preferred_side=preferred_side
        )
        findings.append(
            make_finding(
                finding_id=finding_id,
                category="security-config",
                severity="high",
                detection="deterministic",
                title=title,
                evidence=evidence,
                possible_impacts=list(impacts),
                suggested_checks=list(checks),
            )
        )

    return findings
