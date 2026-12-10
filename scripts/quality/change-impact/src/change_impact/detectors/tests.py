from __future__ import annotations

import re
from typing import Any, Sequence

from ._common import (
    FileDiffProto,
    LineProto,
    classify_match_action,
    collect_changed_line_evidence,
    file_level_evidence,
    iter_hunks,
    line_evidence,
    make_finding,
    match_glob,
    normalize_match_path,
    path_basename,
)

TEST_FILE_NAME_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"^test_.*\.py$"),
    re.compile(r"^.*_test\.py$"),
    re.compile(r"^.*\.(?:test|spec)\.(?:js|jsx|ts|tsx|mjs|cjs)$"),
    re.compile(r"^.*_test\.go$"),
    re.compile(r"^.*(?:Test|Tests|Spec)\.(?:java|kt|cs)$"),
    re.compile(r"^.*_(?:test|spec)\.rb$"),
)

TEST_CONFIG_EXACT_NAMES: frozenset[str] = frozenset(
    {
        "pytest.ini",
        ".pytest.ini",
        "conftest.py",
        "tox.ini",
        ".coveragerc",
        "jest.config.js",
        "jest.config.ts",
        "jest.config.cjs",
        "jest.config.mjs",
        "jest.config.json",
        "vitest.config.js",
        "vitest.config.ts",
        "vitest.config.mts",
        "vitest.config.mjs",
        "playwright.config.js",
        "playwright.config.ts",
        "cypress.config.js",
        "cypress.config.ts",
        "karma.conf.js",
        ".mocharc.json",
        ".mocharc.yml",
        ".mocharc.yaml",
        ".mocharc.js",
        "phpunit.xml",
        "phpunit.xml.dist",
    }
)

PY_TEST_DEF_RE = re.compile(r"^\s*(?:async\s+)?def\s+(test_[A-Za-z0-9_]+)\s*\(")
JS_TEST_DEF_RE = re.compile(r"""^\s*(?:it|test)\s*\(\s*(['"`])(.+?)\1""")
JS_SKIPPED_TEST_DEF_RE = re.compile(
    r"""^\s*(?:(?:it|test)\.skip|xit|xtest|test\.fixme)\s*\(\s*(['"`])(.+?)\1"""
)
GO_TEST_DEF_RE = re.compile(r"^\s*func\s+(Test[A-Za-z0-9_]+)\s*\(")
RUST_TEST_DEF_RE = re.compile(r"^\s*(?:pub\s+)?(?:async\s+)?fn\s+(test_[A-Za-z0-9_]+)\s*\(")
JVM_CS_TEST_DEF_RE = re.compile(
    r"^\s*(?:(?:public|private|internal|protected|static|async|override)\s+)*"
    r"(?:void|Task(?:<[^>]+>)?|fun)\s+(Test[A-Za-z0-9_]+|[A-Za-z0-9_]+_Should[A-Za-z0-9_]*)\s*\("
)

ASSERTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"^\s*assert\b"),
    re.compile(r"^\s*self\.assert[A-Z][A-Za-z0-9_]*\s*\("),
    re.compile(r"^\s*with\s+self\.assert(?:Raises|Warns|Logs|NoLogs)\w*\s*\("),
    re.compile(r"^\s*(?:with\s+)?pytest\.(?:raises|warns)\s*\("),
    re.compile(r"^\s*expect\s*\("),
    re.compile(r"^\s*assert(?:\.[A-Za-z0-9_]+)?\s*\("),
    re.compile(r"^\s*(?:assert|require)\.[A-Z][A-Za-z0-9_]*\s*\("),
    re.compile(r"^\s*t\.(?:Fatal|Fatalf|Error|Errorf|Fail|FailNow)\s*\("),
    re.compile(r"^\s*assert(?:_eq|_ne)?!\s*\("),
    re.compile(r"^\s*(?:Assert|Assertions)\.[A-Za-z0-9_]+\s*\("),
)

SKIP_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"@pytest\.mark\.skip(?:if)?\b"),
    re.compile(r"@pytest\.mark\.xfail\b"),
    re.compile(r"\bpytest\.(?:skip|xfail)\s*\("),
    re.compile(r"@unittest\.skip(?:If|Unless)?\b"),
    re.compile(r"@unittest\.expectedFailure\b"),
    re.compile(r"\bself\.skipTest\s*\("),
    re.compile(r"\braise\s+unittest\.SkipTest\b"),
    re.compile(r"\b(?:it|test|describe)\.skip\s*\("),
    re.compile(r"\b(?:xit|xtest|xdescribe)\s*\("),
    re.compile(r"\btest\.fixme\s*\("),
    re.compile(r"\bt\.Skip(?:f|Now)?\s*\("),
    re.compile(r"#\[ignore(?:\s*=|\])"),
    re.compile(r"@Disabled\b"),
    re.compile(r"@Ignore\b"),
    re.compile(r"\[(?:Fact|Theory)\s*\([^)]*\bSkip\s*="),
    re.compile(r"\[Ignore\b"),
)

SECTION_HEADER_RE = re.compile(r"^\s*\[\s*([^\]]+?)\s*\]\s*(?:#.*)?$")
COMMENT_ONLY_RE = re.compile(r"^\s*(?:#(?!\[)|//|/\*|\*)")


def _is_test_file(path: str | None) -> bool:
    if path is None:
        return False
    norm = normalize_match_path(path)
    base = path_basename(norm)
    if base in TEST_CONFIG_EXACT_NAMES:
        return False
    for pattern in TEST_FILE_NAME_PATTERNS:
        if pattern.match(base):
            return True
    if match_glob(norm, "**/__tests__/*.js") or match_glob(norm, "**/__tests__/*.ts"):
        return True
    if match_glob(norm, "**/__tests__/*.jsx") or match_glob(norm, "**/__tests__/*.tsx"):
        return True
    if match_glob(norm, "tests/**/*.rs"):
        return True
    return False


def _is_test_config_file(path: str | None) -> bool:
    if path is None:
        return False
    return path_basename(path) in TEST_CONFIG_EXACT_NAMES


def _extract_test_func_name(text: str) -> str | None:
    if COMMENT_ONLY_RE.match(text):
        return None
    for regex in (
        PY_TEST_DEF_RE,
        GO_TEST_DEF_RE,
        RUST_TEST_DEF_RE,
        JVM_CS_TEST_DEF_RE,
    ):
        match = regex.match(text)
        if match:
            return match.group(1)
    js_match = JS_TEST_DEF_RE.match(text)
    if js_match:
        return js_match.group(2)
    return None


def _is_assertion_line(text: str) -> bool:
    if COMMENT_ONLY_RE.match(text):
        return False
    return any(pattern.match(text) for pattern in ASSERTION_PATTERNS)


def _is_skip_marker_line(text: str) -> bool:
    if COMMENT_ONLY_RE.match(text):
        return False
    return any(pattern.search(text) for pattern in SKIP_PATTERNS)


def _iter_edit_blocks(hunk: Sequence[LineProto]) -> list[tuple[list[LineProto], list[LineProto]]]:
    """Group contiguous '-' and '+' lines inside a hunk into edit blocks."""
    blocks: list[tuple[list[LineProto], list[LineProto]]] = []
    cur_rem: list[LineProto] = []
    cur_add: list[LineProto] = []

    for line in hunk:
        if line.kind == "-":
            cur_rem.append(line)
        elif line.kind == "+":
            cur_add.append(line)
        else:
            if cur_rem or cur_add:
                blocks.append((cur_rem, cur_add))
                cur_rem = []
                cur_add = []
    if cur_rem or cur_add:
        blocks.append((cur_rem, cur_add))
    return blocks


def _detect_embedded_test_config(file_diff: FileDiffProto) -> list[dict[str, Any]]:
    """Detect changes inside [tool.pytest*]/[tool.coverage*] in pyproject.toml or setup.cfg."""
    eff = file_diff.new_path if file_diff.new_path is not None else file_diff.old_path
    if eff is None:
        return []
    base = path_basename(eff)
    if base not in ("pyproject.toml", "setup.cfg"):
        return []

    matched_lines: list[LineProto] = []
    for hunk in iter_hunks(file_diff.lines):
        in_test_section = False
        for line in hunk:
            sec_match = SECTION_HEADER_RE.match(line.text)
            if sec_match:
                sec = sec_match.group(1).strip().lower()
                if base == "pyproject.toml":
                    in_test_section = sec.startswith(
                        ("tool.pytest", "tool.coverage")
                    )
                else:
                    in_test_section = sec == "tool:pytest" or sec.startswith(
                        ("coverage:", "pytest")
                    )
                if in_test_section and line.kind in ("+", "-"):
                    matched_lines.append(line)
                continue
            if in_test_section and line.kind in ("+", "-") and line.text.strip():
                matched_lines.append(line)

    if not matched_lines:
        return []

    evidence = [
        line_evidence(
            file_diff,
            ln,
            f"Test or coverage configuration section in '{base}' was modified",
        )
        for ln in matched_lines[:10]
    ]
    return [
        make_finding(
            finding_id="test-config-modified",
            category="testing",
            severity="medium",
            detection="deterministic",
            title="Test configuration modified",
            evidence=evidence,
            possible_impacts=[
                "test discovery, execution flags, or coverage thresholds may have changed",
            ],
            suggested_checks=["test-suite-review", "test-coverage-check"],
        )
    ]


def detect_tests(
    diff: Sequence[FileDiffProto],
    sensitive_paths: Sequence[str] | None = None,
) -> list[dict[str, Any]]:
    del sensitive_paths
    findings: list[dict[str, Any]] = []

    for file_diff in diff:
        # 1. Dedicated test configuration files.
        old_is_cfg = _is_test_config_file(file_diff.old_path)
        new_is_cfg = _is_test_config_file(file_diff.new_path)
        if old_is_cfg or new_is_cfg:
            action, preferred_side = classify_match_action(
                file_diff, old_is_cfg, new_is_cfg
            )
            if action == "added":
                finding_id = "test-config-added"
                title = "Test configuration added"
                detail = "Test configuration file was added"
            elif action == "deleted":
                finding_id = "test-config-deleted"
                title = "Test configuration deleted"
                detail = "Test configuration file was deleted"
            else:
                finding_id = "test-config-modified"
                title = "Test configuration modified"
                detail = "Test configuration file was modified"

            findings.append(
                make_finding(
                    finding_id=finding_id,
                    category="testing",
                    severity="medium",
                    detection="deterministic",
                    title=title,
                    evidence=collect_changed_line_evidence(
                        file_diff, detail, preferred_side=preferred_side
                    ),
                    possible_impacts=[
                        "test discovery, execution flags, fixtures, or coverage thresholds may have changed",
                    ],
                    suggested_checks=["test-suite-review", "test-coverage-check"],
                )
            )
            continue

        # 2. Embedded test config sections in pyproject.toml / setup.cfg.
        embedded = _detect_embedded_test_config(file_diff)
        if embedded:
            findings.extend(embedded)

        # 3. Test files.
        old_is_test = _is_test_file(file_diff.old_path)
        new_is_test = _is_test_file(file_diff.new_path)
        if not old_is_test and not new_is_test:
            continue

        # 3a. Deleted test file (or renamed out of test naming).
        if old_is_test and not new_is_test:
            removed_funcs = [
                ln
                for ln in file_diff.lines
                if ln.kind == "-" and _extract_test_func_name(ln.text) is not None
            ]
            if removed_funcs:
                evidence = [
                    line_evidence(
                        file_diff,
                        ln,
                        f"Test file '{file_diff.old_path}' was deleted",
                    )
                    for ln in removed_funcs[:5]
                ]
            else:
                changed_rem = [
                    ln for ln in file_diff.lines if ln.kind == "-" and ln.text.strip()
                ]
                if changed_rem:
                    evidence = [
                        line_evidence(
                            file_diff,
                            ln,
                            f"Test file '{file_diff.old_path}' was deleted",
                        )
                        for ln in changed_rem[:5]
                    ]
                else:
                    evidence = [
                        file_level_evidence(
                            file_diff,
                            f"Test file '{file_diff.old_path}' was deleted",
                            preferred_side="old",
                        )
                    ]

            findings.append(
                make_finding(
                    finding_id="test-file-deleted",
                    category="testing",
                    severity="high",
                    detection="deterministic",
                    title="Test file deleted",
                    evidence=evidence,
                    possible_impacts=[
                        "possible reduction in automated verification coverage",
                    ],
                    suggested_checks=[
                        "test-suite-review",
                        "test-coverage-check",
                    ],
                )
            )
            continue

        # 3b. Added or modified test file: inspect removed functions, removed assertions, added skips.
        added_func_names: set[str] = set()
        for line in file_diff.lines:
            if line.kind == "+":
                fn = _extract_test_func_name(line.text)
                if fn is not None:
                    added_func_names.add(fn)
                else:
                    js_skip = JS_SKIPPED_TEST_DEF_RE.match(line.text)
                    if js_skip and not COMMENT_ONLY_RE.match(line.text):
                        added_func_names.add(js_skip.group(2))

        removed_func_lines: list[tuple[str, LineProto]] = []
        removed_func_blocks: set[int] = set()
        for hunk in iter_hunks(file_diff.lines):
            for block_idx, (rem_lines, add_lines) in enumerate(
                _iter_edit_blocks(hunk)
            ):
                # Added skip/disable markers (ignore identical moved skip lines).
                rem_stripped = {ln.text.strip() for ln in rem_lines}
                for ln in add_lines:
                    if (
                        _is_skip_marker_line(ln.text)
                        and ln.text.strip() not in rem_stripped
                    ):
                        findings.append(
                            make_finding(
                                finding_id="test-skip-added",
                                category="testing",
                                severity="high",
                                detection="deterministic",
                                title="Test skip or disable marker added",
                                evidence=[
                                    line_evidence(
                                        file_diff,
                                        ln,
                                        "Test skip or disable marker was added",
                                    )
                                ],
                                possible_impacts=[
                                    "possible reduction in executed test coverage",
                                ],
                                suggested_checks=["test-suite-review"],
                            )
                        )

                # Check removed test functions in this block.
                block_removed_funcs: list[tuple[str, LineProto]] = []
                for ln in rem_lines:
                    fn = _extract_test_func_name(ln.text)
                    if fn is not None and fn not in added_func_names:
                        block_removed_funcs.append((fn, ln))

                if block_removed_funcs:
                    for fn, ln in block_removed_funcs:
                        removed_func_lines.append((fn, ln))
                    # Avoid duplicating assertion-removed noise for assertions inside a removed test function block.
                    removed_func_blocks.add(block_idx)
                    continue

                # Check net removed assertions in this edit block.
                rem_asserts = [ln for ln in rem_lines if _is_assertion_line(ln.text)]
                add_asserts = [ln for ln in add_lines if _is_assertion_line(ln.text)]
                if len(rem_asserts) > len(add_asserts):
                    detail = (
                        "Test assertion line was removed"
                        if not add_asserts
                        else (
                            f"Test assertion count decreased in edit block "
                            f"({len(rem_asserts)} removed, {len(add_asserts)} added)"
                        )
                    )
                    findings.append(
                        make_finding(
                            finding_id="test-assertion-removed",
                            category="testing",
                            severity="medium",
                            detection="deterministic",
                            title="Test assertion removed",
                            evidence=[
                                line_evidence(file_diff, ln, detail)
                                for ln in rem_asserts[:5]
                            ],
                            possible_impacts=[
                                "possible reduction in assertion coverage or verification strength",
                            ],
                            suggested_checks=["test-suite-review"],
                        )
                    )

        for fn, ln in removed_func_lines:
            findings.append(
                make_finding(
                    finding_id="test-function-removed",
                    category="testing",
                    severity="high",
                    detection="deterministic",
                    title="Test function removed",
                    evidence=[
                        line_evidence(
                            file_diff,
                            ln,
                            f"Test function '{fn}' was removed",
                        )
                    ],
                    possible_impacts=[
                        "possible reduction in automated verification coverage",
                    ],
                    suggested_checks=["test-suite-review", "test-coverage-check"],
                )
            )

    return findings
