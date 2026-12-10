from __future__ import annotations

import posixpath
import re
from typing import Any, Sequence

from ._common import (
    FileDiffProto,
    LineProto,
    collect_changed_line_evidence,
    line_evidence,
    make_finding,
    match_glob,
    normalize_match_path,
)

CODE_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".py",
        ".js",
        ".jsx",
        ".ts",
        ".tsx",
        ".mjs",
        ".cjs",
        ".go",
        ".rs",
        ".java",
        ".kt",
        ".cs",
        ".rb",
        ".php",
        ".c",
        ".cc",
        ".cpp",
        ".h",
        ".hpp",
        ".sh",
        ".bash",
        ".ps1",
        ".sql",
        ".rego",
    }
)

EXCLUDED_HEURISTIC_DIR_SEGMENTS: frozenset[str] = frozenset(
    {
        "docs",
        "doc",
        "tests",
        "test",
        "__tests__",
        "fixtures",
        "testdata",
        "examples",
    }
)

DOMAIN_PATH_TOKENS: tuple[tuple[str, frozenset[str]], ...] = (
    (
        "authentication",
        frozenset(
            {
                "auth",
                "authn",
                "authentication",
                "login",
                "logout",
                "oauth",
                "oidc",
                "saml",
                "sso",
                "jwt",
                "session",
                "sessions",
                "passwd",
                "password",
                "credential",
                "credentials",
                "mfa",
                "totp",
                "webauthn",
            }
        ),
    ),
    (
        "authorization",
        frozenset(
            {
                "authz",
                "authorization",
                "rbac",
                "abac",
                "acl",
                "permission",
                "permissions",
                "accesscontrol",
                "guard",
                "guards",
            }
        ),
    ),
    (
        "cryptography",
        frozenset(
            {
                "crypto",
                "cryptography",
                "cipher",
                "ciphers",
                "encrypt",
                "encryption",
                "decrypt",
                "decryption",
                "signing",
                "signature",
                "signatures",
                "tls",
                "ssl",
                "x509",
                "pki",
                "cert",
                "certs",
                "certificate",
                "certificates",
                "kms",
                "keystore",
                "hmac",
                "jwks",
                "ed25519",
                "rsa",
                "aes",
            }
        ),
    ),
    (
        "secrets",
        frozenset(
            {
                "secret",
                "secrets",
                "vault",
                "keyring",
                "apikey",
            }
        ),
    ),
    (
        "network-boundaries",
        frozenset(
            {
                "firewall",
                "ingress",
                "egress",
                "gateway",
                "cors",
                "csrf",
                "ssrf",
                "ratelimit",
                "proxy",
                "sandbox",
                "mtls",
                "allowlist",
                "denylist",
            }
        ),
    ),
    (
        "audit-logging",
        frozenset(
            {
                "audit",
                "auditlog",
            }
        ),
    ),
)

DOMAIN_CODE_PATTERNS: tuple[tuple[str, tuple[re.Pattern[str], ...]], ...] = (
    (
        "cryptography",
        (
            re.compile(r"\bcryptography\.hazmat\b"),
            re.compile(r"\bcryptography\.fernet\b"),
            re.compile(r"\bnacl\.signing\b"),
            re.compile(r"\bhashlib\.(?:pbkdf2_hmac|scrypt)\b"),
            re.compile(r"\bhmac\.compare_digest\b"),
            re.compile(r"\bssl\.(?:create_default_context|SSLContext)\b"),
            re.compile(r"\bcrypto\.(?:createCipheriv|createDecipheriv|createSign|createVerify|subtle)\b"),
            re.compile(r"\b(?:Ed25519PrivateKey|Ed25519PublicKey|RSA\.generate)\b"),
            re.compile(r"\b(?:bcrypt|argon2)\."),
        ),
    ),
    (
        "authentication",
        (
            re.compile(r"\bjwt\.(?:decode|encode)\s*\("),
            re.compile(r"\bOAuth2PasswordBearer\b"),
            re.compile(r"\b(?:verify_password|check_password_hash|authenticate_user)\s*\("),
            re.compile(r"\bpassport\.authenticate\s*\("),
        ),
    ),
    (
        "authorization",
        (
            re.compile(r"@(?:requires_permission|permission_required|login_required)\b"),
            re.compile(r"\b(?:check_permission|enforce_rbac)\s*\("),
        ),
    ),
    (
        "secrets",
        (
            re.compile(r"\bkeyring\.(?:get_password|set_password)\s*\("),
            re.compile(r"\bhvac\.Client\s*\("),
            re.compile(r"\b(?:SecretManagerServiceClient|KeyVault)\b"),
            re.compile(r"\b(?:load_private_key|load_pem_private_key)\s*\("),
        ),
    ),
    (
        "network-boundaries",
        (
            re.compile(r"\bCORSMiddleware\b"),
            re.compile(r"\bAccess-Control-Allow-Origin\b"),
            re.compile(r"\b(?:Content-Security-Policy|Strict-Transport-Security|X-Frame-Options)\b"),
            re.compile(r"\bverify\s*=\s*False\b"),
            re.compile(r"\bssl\.CERT_NONE\b|\bCERT_NONE\b"),
            re.compile(r"\bcheck_hostname\s*=\s*False\b"),
        ),
    ),
    (
        "audit-logging",
        (
            re.compile(r"\b(?:audit_log|log_audit_event|emit_audit_event)\s*\("),
            re.compile(r"\bAuditLogger\b"),
        ),
    ),
)

DOMAIN_IMPACTS: dict[str, list[str]] = {
    "authentication": [
        "authentication or identity-handling behavior may have changed and require targeted reassessment",
    ],
    "authorization": [
        "authorization or access-control enforcement may have changed and require targeted reassessment",
    ],
    "cryptography": [
        "cryptographic primitives, key handling, or signature verification logic may have changed and require targeted reassessment",
    ],
    "secrets": [
        "secret retrieval, storage, or credential handling may have changed and require targeted reassessment",
    ],
    "network-boundaries": [
        "network boundary, TLS verification, or cross-origin handling may have changed and require targeted reassessment",
    ],
    "audit-logging": [
        "audit logging or security-relevant event recording may have changed and require targeted reassessment",
    ],
}

DOMAIN_CHECKS: dict[str, list[str]] = {
    "authentication": ["targeted-security-review", "authentication-review"],
    "authorization": ["targeted-security-review", "access-control-review"],
    "cryptography": ["targeted-security-review", "cryptography-review"],
    "secrets": ["targeted-security-review", "secret-handling-review"],
    "network-boundaries": ["targeted-security-review", "network-boundary-review"],
    "audit-logging": ["targeted-security-review", "audit-logging-review"],
}

COMMENT_ONLY_RE = re.compile(r"^\s*(?:#|//|/\*|\*)")


def _is_eligible_code_path(path: str | None) -> bool:
    if path is None:
        return False
    norm = normalize_match_path(path)
    parts = [p.lower() for p in norm.split("/") if p]
    if any(part in EXCLUDED_HEURISTIC_DIR_SEGMENTS for part in parts[:-1]):
        return False
    base = posixpath.basename(norm)
    if base.startswith("test_") or base.endswith("_test.py"):
        return False
    _, ext = posixpath.splitext(base.lower())
    return ext in CODE_EXTENSIONS


def _path_tokens(path: str) -> set[str]:
    norm = normalize_match_path(path)
    stem = posixpath.splitext(norm)[0]
    tokens = {tok.lower() for tok in re.split(r"[/._-]+", stem) if tok}
    # Also allow adjacent compound tokens like audit_log -> auditlog, rate_limit -> ratelimit.
    raw_segments = [seg.lower() for seg in norm.split("/") if seg]
    for seg in raw_segments:
        base_seg = posixpath.splitext(seg)[0]
        tokens.add(re.sub(r"[_-]+", "", base_seg))
    return tokens


def _match_path_domains(path: str | None) -> list[str]:
    if not _is_eligible_code_path(path):
        return []
    assert path is not None
    tokens = _path_tokens(path)
    matched: list[str] = []
    for domain, domain_tokens in DOMAIN_PATH_TOKENS:
        if tokens & domain_tokens:
            matched.append(domain)
    return matched


def _match_custom_pattern(
    file_diff: FileDiffProto, patterns: Sequence[str]
) -> tuple[str, str] | None:
    for pattern in patterns:
        if file_diff.new_path is not None and match_glob(file_diff.new_path, pattern):
            return (pattern, "new")
        if file_diff.old_path is not None and match_glob(file_diff.old_path, pattern):
            return (pattern, "old")
    return None


def _match_code_patterns(
    file_diff: FileDiffProto,
) -> tuple[list[str], list[LineProto]]:
    if not (
        _is_eligible_code_path(file_diff.new_path)
        or _is_eligible_code_path(file_diff.old_path)
    ):
        return ([], [])

    domains: list[str] = []
    seen_domains: set[str] = set()
    matched_lines: list[LineProto] = []
    seen_line_ids: set[int] = set()

    for idx, line in enumerate(file_diff.lines):
        if line.kind not in ("+", "-"):
            continue
        if COMMENT_ONLY_RE.match(line.text):
            continue
        for domain, patterns in DOMAIN_CODE_PATTERNS:
            if any(p.search(line.text) for p in patterns):
                if domain not in seen_domains:
                    seen_domains.add(domain)
                    domains.append(domain)
                if idx not in seen_line_ids:
                    seen_line_ids.add(idx)
                    matched_lines.append(line)

    return (domains, matched_lines)


def detect_sensitive_areas(
    diff: Sequence[FileDiffProto],
    sensitive_paths: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    custom_patterns = tuple(sensitive_paths) if sensitive_paths else ()
    findings: list[dict[str, Any]] = []

    for file_diff in diff:
        # 1. Explicit configured sensitive_paths globs.
        custom_hit = _match_custom_pattern(file_diff, custom_patterns)
        if custom_hit is not None:
            pattern, preferred_side = custom_hit
            detail = f"Path matched configured sensitive pattern '{pattern}'"
            findings.append(
                make_finding(
                    finding_id="sensitive-area-changed",
                    category="security-sensitive-code",
                    severity="medium",
                    detection="heuristic",
                    title="Configured security-sensitive path changed",
                    evidence=collect_changed_line_evidence(
                        file_diff, detail, preferred_side=preferred_side
                    ),
                    possible_impacts=[
                        "a configured security-sensitive area changed and may require targeted reassessment",
                    ],
                    suggested_checks=["targeted-security-review"],
                )
            )
            continue

        # 2. Built-in conservative path-token and code-pattern heuristics.
        new_domains = _match_path_domains(file_diff.new_path)
        old_domains = _match_path_domains(file_diff.old_path)
        path_domains: list[str] = []
        for dom in new_domains + old_domains:
            if dom not in path_domains:
                path_domains.append(dom)

        code_domains, matched_code_lines = _match_code_patterns(file_diff)

        all_domains: list[str] = list(path_domains)
        for dom in code_domains:
            if dom not in all_domains:
                all_domains.append(dom)

        if not all_domains:
            continue

        preferred_side = (
            "new"
            if (new_domains or code_domains or file_diff.old_path is None)
            else "old"
        )
        domain_label = ", ".join(all_domains)

        if matched_code_lines and not path_domains:
            evidence = [
                line_evidence(
                    file_diff,
                    ln,
                    f"Changed line matched heuristic pattern for sensitive area ({domain_label})",
                )
                for ln in matched_code_lines[:10]
            ]
        else:
            evidence = collect_changed_line_evidence(
                file_diff,
                f"Path matched heuristic sensitive area ({domain_label})",
                preferred_side=preferred_side,
            )

        impacts: list[str] = []
        checks: list[str] = []
        for dom in all_domains:
            for imp in DOMAIN_IMPACTS.get(dom, []):
                if imp not in impacts:
                    impacts.append(imp)
            for chk in DOMAIN_CHECKS.get(dom, []):
                if chk not in checks:
                    checks.append(chk)

        findings.append(
            make_finding(
                finding_id="sensitive-area-changed",
                category="security-sensitive-code",
                severity="medium",
                detection="heuristic",
                title=f"Security-sensitive area changed ({domain_label})",
                evidence=evidence,
                possible_impacts=impacts,
                suggested_checks=checks,
            )
        )

    return findings
