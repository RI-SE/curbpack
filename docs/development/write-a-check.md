# Write a Check program

This page is for someone writing a program that curbcheck starts. A product team that only wants to reuse a program this installation already has follows [Add a Check this installation does not ship](../user-guides/extra-checks.md).

The contract is those sections, and they win if this page and they ever disagree:

- [Extra Check descriptions](../reference/curbcheck-cli.md#extra-check-descriptions) — the five keys, what is rejected, and how a listed program is started
- [The programs the runner starts](../reference/curbcheck-cli.md#the-programs-the-runner-starts) — argv and the pass rule
- [Outputs — Check-tool response](../reference/outputs.md#check-tool-response) — the JSON object on stdout

Do not add a Check id to `checks/available_checks.json` for a program that belongs to one product. Do not add a Claim field, a Pack field, or a run-result field. The description file holds no script, no path to execute, and no URL that curbcheck fetches.

## What the runner starts

```text
<command> <check-id> --repo <absolute repository path> --args <json object>
```

`<command>` is the `command` in the description: one executable name on `PATH`. The working directory is an empty temporary directory, so a relative open goes through `--repo`. Apart from this installation's own `checks/bin`, a program that resolves inside the product repository is refused and the Check is `fail`.

Stdout is one JSON object. Exit 0 after writing it, including when `status` is `fail`. A usage error may exit 2. A pass is kept only when the process exits 0 and the object says `pass`. Anything else becomes `fail`.

```json
{"status": "pass"}
```

```json
{"status": "fail", "detail": "SECURITY.md does not contain the line", "remediation_hint": "Add the expected line to the file."}
```

`detail` on `fail` is a non-empty string. `remediation_hint` on `fail` is optional. When it is a non-empty string, the runner copies it, including surrounding spaces. A blank hint is omitted. A pass that includes the hint is stored as `{"status": "pass"}`. Any other key is ignored. `skipped` is produced by the runner for a skipped Claim. The program does not emit it.

A traceback on stderr and a non-zero exit, with no usable object on stdout, is recorded as `check tool '<command>' failed`. The traceback is not the detail.

## Description

`args_schema` is the JSON Schema subset under Argument validation on the reference page. A keyword that page does not list is ignored, including `enum`, `pattern`, and `$ref`. This description expects a relative `path` and a `line`:

```json
{
  "format_version": 1,
  "id": "line_present",
  "command": "curbcheck-line",
  "args_schema": {
    "type": "object",
    "additionalProperties": false,
    "required": ["path", "line"],
    "properties": {
      "path": { "type": "string", "minLength": 1 },
      "line": { "type": "string", "minLength": 1 }
    }
  },
  "remediation_hint": "Install curbcheck-line so that it is on PATH."
}
```

Register it with `curbcheck --add-check`, as the user guide describes. The Claim entry is `{ "check": "line_present", "args": { "path": "SECURITY.md", "line": "Contact:" } }`.

Install the program on `PATH` under the name `curbcheck-line`. In a source checkout the runner puts `checks/bin` on the child's `PATH` first, then the environment's `PATH`, and puts the repository root on `PYTHONPATH`. A packaged `curbcheck` finds a listed command on the job's `PATH`. A name that collides with a shipped tool in `checks/bin` starts that tool. Only `curbcheck-exist` accepts an id it was not registered under.

`remediation_hint` in the description is what the result carries when the program cannot be started. The hint in the program's own `fail` object is what the result carries when the program did start.

## A program that answers `line_present`

The runner does not import this file. It starts the executable.

```python
#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("check")
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--args", required=True)
    ns = parser.parse_args()
    try:
        payload = json.loads(ns.args)
    except json.JSONDecodeError:
        payload = None
    if not isinstance(payload, dict) or ns.check != "line_present":
        result = {"status": "fail", "detail": "check args are not an object"}
    else:
        rel = str(payload.get("path") or "")
        line = str(payload.get("line") or "")
        path = ns.repo / rel
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        if line and line in text.splitlines():
            result = {"status": "pass"}
        else:
            result = {
                "status": "fail",
                "detail": f"{rel} does not contain the line",
                "remediation_hint": "Add the expected line to the file.",
            }
    sys.stdout.write(json.dumps(result) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

Give the file a shebang, mark it executable, and install it as `curbcheck-line`. Hand-testing is `curbcheck-line line_present --repo /path/to/product-repo --args '{"path":"SECURITY.md","line":"Contact:"}'`. Judge the repository command, or the JSON `status`, for the Check outcome. The process exit of a parsed result stays 0.

## Prompt for an agent

Give Claude or Cursor this prompt. It points at the pages above. It is not a second specification. If a sentence here and one of those pages disagree, follow the page.

```text
Read docs/user-guides/extra-checks.md and docs/development/write-a-check.md.
The format and the process contract are the sections those pages name in
docs/reference/curbcheck-cli.md and docs/reference/outputs.md.
Follow those pages. Do not invent a Check id in checks/available_checks.json,
a Claim field, a Pack field, or a run-result field.
The description has exactly the five version-1 keys. command is one executable
name on PATH. Do not put a directory, a script, or a URL to fetch in that file.
The runner starts: <command> <check-id> --repo <absolute path> --args <json>
in an empty temporary directory. Stdout is one JSON object. A pass is exit 0
and {"status":"pass"}. Exit 0 after a fail object too.
```
