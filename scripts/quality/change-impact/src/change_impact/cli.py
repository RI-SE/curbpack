"""Command-line interface for change-impact."""

from __future__ import annotations

import argparse
from contextlib import nullcontext
import json
from pathlib import Path
import sys
from typing import Any, Sequence, TextIO

from . import git_source
from .analyse import analyse

SCHEMA_VERSION = "0.1.0"

_VALUE_OPTIONS = frozenset({"-o", "--output", "--diff", "--sensitive-path"})
_FLAG_OPTIONS = frozenset({"--pretty", "--stdin", "-h", "--help"})


class _CLIError(Exception):
    """Structured CLI error carrying an exit code."""

    def __init__(self, message: str, *, exit_code: int = 1) -> None:
        super().__init__(message)
        self.exit_code = exit_code


class _StreamArgumentParser(argparse.ArgumentParser):
    """ArgumentParser that routes help/errors to caller-supplied streams."""

    def __init__(
        self,
        *args: Any,
        out_stream: TextIO,
        err_stream: TextIO,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self._out_stream = out_stream
        self._err_stream = err_stream

    def _print_message(self, message: str, file: TextIO | None = None) -> None:
        if not message:
            return
        target = self._err_stream if file is sys.stderr else self._out_stream
        target.write(message)

    def error(self, message: str) -> None:
        self.print_usage(self._err_stream)
        self._err_stream.write(f"{self.prog}: error: {message}\n")
        raise SystemExit(2)


def _find_history_token(argv: Sequence[str]) -> int | None:
    """Return index of leading ``history`` subcommand token before ``--``, or None."""
    idx = 0
    total = len(argv)
    while idx < total:
        token = argv[idx]
        if token == "--":
            return None
        if token in _VALUE_OPTIONS:
            idx += 2
            continue
        if any(token.startswith(f"{opt}=") for opt in _VALUE_OPTIONS):
            idx += 1
            continue
        if token.startswith("-o") and len(token) > 2:
            idx += 1
            continue
        if token in _FLAG_OPTIONS:
            idx += 1
            continue
        if token.startswith("-"):
            return None
        return idx if token == "history" else None
    return None


def _add_common_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "-o",
        "--output",
        metavar="FILE",
        help="Write JSON/JSONL output to FILE instead of stdout.",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Indent JSON output (ignored in history mode to keep JSONL compact).",
    )
    parser.add_argument(
        "--sensitive-path",
        action="append",
        metavar="GLOB",
        default=None,
        help="Repeatable glob pattern for heuristic security-sensitive paths.",
    )


def _build_main_parser(
    *, out_stream: TextIO, err_stream: TextIO
) -> _StreamArgumentParser:
    parser = _StreamArgumentParser(
        prog="change-impact",
        description=(
            "Analyse a Git diff or unified-diff input and emit schema 0.1.0 JSON. "
            "Use 'change-impact history <rev-range|--all>' for JSONL commit history."
        ),
        out_stream=out_stream,
        err_stream=err_stream,
    )
    _add_common_options(parser)
    parser.add_argument(
        "--diff",
        metavar="FILE",
        help="Read unified diff from FILE (no Git repository required).",
    )
    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read unified diff from stdin (no Git repository required).",
    )
    parser.add_argument(
        "revisions",
        nargs="*",
        metavar="REV",
        help="0 revisions (HEAD..working tree), 1 revision (REV..working tree), or 2 revisions (REV1..REV2).",
    )
    return parser


def _build_history_parser(
    *, out_stream: TextIO, err_stream: TextIO
) -> _StreamArgumentParser:
    parser = _StreamArgumentParser(
        prog="change-impact history",
        description=(
            "Analyse non-merge commits in deterministic oldest-first topological order "
            "and emit compact JSONL (one record per commit)."
        ),
        out_stream=out_stream,
        err_stream=err_stream,
    )
    _add_common_options(parser)
    parser.add_argument(
        "--all",
        dest="all_refs",
        action="store_true",
        help="Traverse all reachable non-merge commits across all refs.",
    )
    parser.add_argument(
        "rev_range",
        nargs="?",
        metavar="REV_RANGE",
        help="Revision or revision range (e.g. main, HEAD~20..HEAD).",
    )
    return parser


def _validate_sensitive_paths(paths: list[str] | None) -> list[str] | None:
    if paths is None:
        return None
    validated: list[str] = []
    for pattern in paths:
        if not pattern or not pattern.strip() or "\x00" in pattern:
            raise _CLIError(
                f"invalid --sensitive-path glob: {pattern!r}", exit_code=2
            )
        validated.append(pattern)
    return validated


def _invoke_analyse(
    text: str,
    *,
    source: dict[str, Any],
    sensitive_paths: list[str] | None,
    source_loader: git_source.SourceLoader | None = None,
) -> dict[str, Any]:
    return analyse(
        text,
        source=source,
        sensitive_paths=sensitive_paths,
        source_loader=source_loader,
    )


def _attach_untracked_limitation(
    report: dict[str, Any], source: dict[str, Any]
) -> dict[str, Any]:
    untracked = source.get("excluded_untracked")
    if not untracked:
        return report
    limitations = list(report.get("limitations") or [])
    if not any("untracked" in str(item).lower() for item in limitations):
        limitations.append(
            f"{len(untracked)} untracked file(s) excluded from working-tree diff "
            "(see source.excluded_untracked)"
        )
    updated = dict(report)
    updated["limitations"] = limitations
    return updated


def _serialize_json(record: dict[str, Any], *, pretty: bool) -> str:
    if pretty:
        return json.dumps(record, indent=2, ensure_ascii=False) + "\n"
    return json.dumps(record, separators=(",", ":"), ensure_ascii=False) + "\n"


def _serialize_jsonl(record: dict[str, Any]) -> str:
    return json.dumps(record, separators=(",", ":"), ensure_ascii=False) + "\n"


def _build_history_error_record(
    source: dict[str, Any],
    *,
    stage: str,
    exc: Exception,
) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "source": dict(source),
        "summary": {
            "files_changed": 0,
            "findings": 0,
            "highest_severity": None,
        },
        "findings": [],
        "limitations": [],
        "errors": [],
        "error": {
            "stage": stage,
            "type": type(exc).__name__,
            "message": str(exc),
        },
    }


def _resolve_path(path_arg: str, caller_cwd: Path) -> Path:
    path = Path(path_arg)
    return path if path.is_absolute() else caller_cwd / path


def _read_diff_file(path_arg: str, caller_cwd: Path) -> tuple[str, dict[str, Any]]:
    diff_path = _resolve_path(path_arg, caller_cwd)
    try:
        text = diff_path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise _CLIError(f"cannot read diff file {path_arg!r}: {exc}") from exc
    source: dict[str, Any] = {
        "type": "diff-file",
        "repository": None,
        "from": None,
        "to": None,
        "dirty": False,
        "commit": None,
        "path": path_arg,
    }
    return text, source


def _acquire_single_input(
    args: argparse.Namespace,
    *,
    caller_cwd: Path,
    in_stream: TextIO,
) -> tuple[str, dict[str, Any], git_source.SourceLoader | None]:
    if args.diff is not None and args.stdin:
        raise _CLIError("cannot combine --diff and --stdin", exit_code=2)
    if (args.diff is not None or args.stdin) and args.revisions:
        raise _CLIError(
            "cannot combine revision arguments with --diff or --stdin", exit_code=2
        )
    if len(args.revisions) > 2:
        raise _CLIError(
            f"expected at most 2 revision arguments, got {len(args.revisions)}",
            exit_code=2,
        )

    if args.diff is not None:
        text, source = _read_diff_file(args.diff, caller_cwd)
        return text, source, None
    if args.stdin:
        source = {
            "type": "stdin",
            "repository": None,
            "from": None,
            "to": None,
            "dirty": False,
            "commit": None,
        }
        return in_stream.read(), source, None

    repo_root = git_source.find_repo_root(caller_cwd)
    if not args.revisions:
        acquired = git_source.acquire_working_tree_diff(repo_root)
    elif len(args.revisions) == 1:
        acquired = git_source.acquire_working_tree_diff(repo_root, args.revisions[0])
    else:
        acquired = git_source.acquire_two_ref_diff(
            repo_root, args.revisions[0], args.revisions[1]
        )
    return acquired.diff_text, acquired.source, acquired.source_loader


def _write_output_text(
    text: str,
    *,
    output_arg: str | None,
    caller_cwd: Path,
    out_stream: TextIO,
) -> None:
    if output_arg is None:
        out_stream.write(text)
        return
    out_path = _resolve_path(output_arg, caller_cwd)
    try:
        out_path.write_text(text, encoding="utf-8")
    except OSError as exc:
        raise _CLIError(f"cannot write output file {output_arg!r}: {exc}") from exc


def _run_history(
    args: argparse.Namespace,
    *,
    caller_cwd: Path,
    out_stream: TextIO,
    err_stream: TextIO,
) -> int:
    if args.all_refs and args.rev_range is not None:
        raise _CLIError("cannot combine --all with a revision range", exit_code=2)
    if not args.all_refs and args.rev_range is None:
        raise _CLIError(
            "history requires either a revision/range or --all", exit_code=2
        )
    sensitive_paths = _validate_sensitive_paths(args.sensitive_path)

    repo_root = git_source.find_repo_root(caller_cwd)
    entries = git_source.list_history_commits(
        repo_root, rev_range=args.rev_range, all_refs=args.all_refs
    )

    if args.output is not None:
        out_path = _resolve_path(args.output, caller_cwd)
        try:
            ctx = out_path.open("w", encoding="utf-8")
        except OSError as exc:
            raise _CLIError(
                f"cannot open output file {args.output!r}: {exc}"
            ) from exc
    else:
        ctx = nullcontext(out_stream)

    with ctx as writer:
        for entry in entries:
            source = git_source.build_commit_source(repo_root, entry)
            record = _process_history_commit(
                repo_root,
                entry,
                source=source,
                sensitive_paths=sensitive_paths,
                err_stream=err_stream,
            )
            writer.write(_serialize_jsonl(record))
    return 0


def _process_history_commit(
    repo_root: Path,
    entry: git_source.CommitEntry,
    *,
    source: dict[str, Any],
    sensitive_paths: list[str] | None,
    err_stream: TextIO,
) -> dict[str, Any]:
    try:
        diff_text = git_source.get_commit_diff(repo_root, entry.sha)
        source_loader = git_source.make_commit_source_loader(repo_root, entry)
    except Exception as exc:
        err_stream.write(f"change-impact: commit {entry.sha} git error: {exc}\n")
        return _build_history_error_record(source, stage="git", exc=exc)

    try:
        return _invoke_analyse(
            diff_text,
            source=source,
            sensitive_paths=sensitive_paths,
            source_loader=source_loader,
        )
    except Exception as exc:
        err_stream.write(f"change-impact: commit {entry.sha} analyse error: {exc}\n")
        return _build_history_error_record(source, stage="analyse", exc=exc)


def _run_single(
    args: argparse.Namespace,
    *,
    caller_cwd: Path,
    in_stream: TextIO,
    out_stream: TextIO,
) -> int:
    sensitive_paths = _validate_sensitive_paths(args.sensitive_path)
    diff_text, source, source_loader = _acquire_single_input(
        args, caller_cwd=caller_cwd, in_stream=in_stream
    )
    try:
        report = _invoke_analyse(
            diff_text,
            source=source,
            sensitive_paths=sensitive_paths,
            source_loader=source_loader,
        )
    except ValueError as exc:
        raise _CLIError(f"invalid diff input: {exc}", exit_code=1) from exc

    report = _attach_untracked_limitation(report, source)
    rendered = _serialize_json(report, pretty=args.pretty)
    _write_output_text(
        rendered,
        output_arg=args.output,
        caller_cwd=caller_cwd,
        out_stream=out_stream,
    )
    return 0


def main(
    argv: Sequence[str] | None = None,
    *,
    cwd: Path | str | None = None,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    """Entry point for ``change-impact`` console script and module execution."""
    raw_args = list(sys.argv[1:] if argv is None else argv)
    caller_cwd = Path(cwd) if cwd is not None else Path.cwd()
    in_stream = sys.stdin if stdin is None else stdin
    out_stream = sys.stdout if stdout is None else stdout
    err_stream = sys.stderr if stderr is None else stderr

    history_idx = _find_history_token(raw_args)
    try:
        if history_idx is not None:
            history_args = raw_args[:history_idx] + raw_args[history_idx + 1 :]
            parser = _build_history_parser(
                out_stream=out_stream, err_stream=err_stream
            )
            parsed = parser.parse_args(history_args)
            return _run_history(
                parsed,
                caller_cwd=caller_cwd,
                out_stream=out_stream,
                err_stream=err_stream,
            )

        parser = _build_main_parser(out_stream=out_stream, err_stream=err_stream)
        parsed = parser.parse_args(raw_args)
        return _run_single(
            parsed,
            caller_cwd=caller_cwd,
            in_stream=in_stream,
            out_stream=out_stream,
        )
    except SystemExit as exc:
        return exc.code if isinstance(exc.code, int) else 1
    except (git_source.GitError, _CLIError) as exc:
        exit_code = exc.exit_code if isinstance(exc, _CLIError) else 1
        err_stream.write(f"change-impact: error: {exc}\n")
        return exit_code
