"""Shipped Checks, repository descriptions and their argument schemas."""

from __future__ import annotations

import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from common.errors import CheckError, ModelError
from common.jsonio import read_json, write_json
from common.validate import load_curbpack, validate_curbpack_config

OPS = {">", ">=", "<", "<="}
PROBE_KINDS = {"size", "words", "headers", "token", "pattern", "placeholder"}
_REGISTRY_PATH = Path(__file__).with_name("available_checks.json")
_JSON_TYPES = {
    "object": (dict,), "array": (list,), "string": (str,), "boolean": (bool,),
    "integer": (int,), "number": (int, float), "null": (type(None),),
}


def load_registry() -> dict:
    """The Check registry: id, command, and args JSON Schema."""
    document = json.loads(_REGISTRY_PATH.read_text(encoding="utf-8"))
    if not isinstance(document, dict) or not isinstance(document.get("checks"), list):
        raise CheckError("available_checks.json has no checks list")
    return document


def registry_entry(check: str) -> dict | None:
    for item in load_registry()["checks"]:
        if isinstance(item, dict) and item.get("id") == check:
            return item
    return None


def check_ids() -> list[str]:
    return [item["id"] for item in load_registry()["checks"] if isinstance(item, dict) and isinstance(item.get("id"), str)]


def registered_commands() -> set[str]:
    return {item["command"] for item in load_registry()["checks"] if isinstance(item.get("command"), str)}


def read_check_description(path: Path) -> dict:
    try:
        row = read_json(path)
    except (OSError, ValueError) as exc:
        raise CheckError(f"{path}: cannot read Check description: {exc}") from exc
    fields = {"format_version", "id", "command", "args_schema", "remediation_hint"}
    if not isinstance(row, dict) or set(row) != fields:
        raise ModelError(str(path), "(root)", f"an object with exactly {sorted(fields)}")
    if type(row["format_version"]) is not int or row["format_version"] != 1:
        raise ModelError(str(path), "format_version", "integer 1")
    if not isinstance(row["id"], str) or not re.fullmatch(r"[a-z][a-z0-9_]*", row["id"]):
        raise ModelError(str(path), "id", "a lowercase Check id")
    if not isinstance(row["command"], str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+-]*", row["command"]):
        raise ModelError(str(path), "command", "one executable name")
    _validate_schema_shape(row["args_schema"], path)
    if not isinstance(row["remediation_hint"], str) or not row["remediation_hint"].strip():
        raise ModelError(str(path), "remediation_hint", "a non-empty string")
    return row


def _validate_schema_shape(schema: object, path: Path, where: str = "args_schema") -> None:
    """Check every subschema at load time, even for unused arguments and alternatives."""
    def invalid(reason: str) -> ModelError:
        return ModelError(str(path), "args_schema", f"{where} {reason}")

    if not isinstance(schema, dict):
        raise invalid("to be a JSON object")
    if "type" in schema and (not isinstance(schema["type"], str) or schema["type"] not in _JSON_TYPES):
        raise invalid(f"type to be one of {sorted(_JSON_TYPES)}")
    if "format" in schema and not isinstance(schema["format"], str):
        raise invalid("format to be a string")
    for key in ("minItems", "minLength"):
        if key in schema and (type(schema[key]) is not int or schema[key] < 0):
            raise invalid(f"{key} to be a non-negative integer")
    if "minimum" in schema and type(schema["minimum"]) not in (int, float):
        raise invalid("minimum to be a number")
    if "additionalProperties" in schema and not isinstance(schema["additionalProperties"], bool):
        raise invalid("additionalProperties to be a boolean")
    required = schema.get("required", [])
    if not isinstance(required, list) or not all(isinstance(name, str) for name in required):
        raise invalid("required to be an array of strings")
    properties = schema.get("properties", {})
    if not isinstance(properties, dict):
        raise invalid("properties to be an object")
    for name, child in properties.items():
        _validate_schema_shape(child, path, f"{where}.properties.{name}")
    if "items" in schema:
        _validate_schema_shape(schema["items"], path, f"{where}.items")
    if "oneOf" in schema:
        options = schema["oneOf"]
        if not isinstance(options, list) or not options:
            raise invalid("oneOf to be a non-empty array of schemas")
        for index, option in enumerate(options):
            _validate_schema_shape(option, path, f"{where}.oneOf[{index}]")


def check_config_path(repo: Path, relative: str) -> Path:
    path = repo / relative
    if repo.resolve() not in path.resolve().parents:
        raise CheckError(f"{relative}: expected a file inside the repository")
    return path


def load_check_configs(repo: Path, config: dict) -> list[dict]:
    """Validate even shadowed descriptions before any Check can start."""
    return [read_check_description(check_config_path(repo, name)) for name in config.get("check_configs", [])]


def add_check(repo: Path, descriptor: Path) -> None:
    row = read_check_description(descriptor)
    check = row["id"]
    if registry_entry(check) is not None:
        raise CheckError(f"{descriptor}: Check {check!r} is already shipped")
    from common.validate import read_curbpack, save_curbpack

    config_path = check_config_path(repo, "curbpack.json")
    _model, read_version, current_version = read_curbpack(config_path)
    if read_version < current_version:
        raise ModelError("curbpack.json", "format_version", "the file must be updated")
    config = load_curbpack(config_path)
    relative = f"check_configs/{check}.json"
    destination = check_config_path(repo, relative)
    paths = config.setdefault("check_configs", [])
    rows = load_check_configs(repo, config)
    for name, existing in zip(paths, rows):
        if (repo / name) == destination and existing["id"] != check:
            raise CheckError(f"{relative} already describes another Check")
    for index, existing in enumerate(rows):
        if existing["id"] == check:
            paths[index] = relative
            break
    else:
        paths.append(relative)
    write_json(destination, row)
    save_curbpack(config_path, config)


def validate_check_args(check: str, args: object, *, extra_checks: dict | None = None) -> None:
    entry = registry_entry(check) or (extra_checks or {}).get(check)
    validate_entry_args(check, args, entry)


def validate_entry_args(check: str, args: object, entry: dict | None) -> None:
    if entry is None:
        raise CheckError(f"unknown check type {check!r}")
    schema = entry.get("args_schema")
    if not isinstance(schema, dict):
        raise CheckError(f"check {check!r} has no args schema")
    _validate_json_schema(args, schema, f"check {check}")
    if isinstance(args, dict):
        _safe_paths(args, check)
    if check == "contents":
        for index, probe in enumerate(args["probes"]):
            _validate_probe(probe, index)


def _reject_extra(args: dict, allowed: set[str], where: str) -> None:
    extra = sorted(set(args) - allowed)
    if extra:
        raise ModelError(where, extra[0], f"one of {sorted(allowed)}")


def _safe_rel(value: str, where: str, field: str) -> None:
    if value.startswith("/") or ".." in value.split("/"):
        raise ModelError(where, field, "a relative path inside the repository")


def _validate_json_schema(value: object, schema: dict, where: str) -> None:
    if "oneOf" in schema:
        matched = 0
        first_error: ModelError | None = None
        for option in schema["oneOf"]:
            try:
                _validate_json_schema(value, option, where)
            except ModelError as exc:
                if first_error is None:
                    first_error = exc
            else:
                matched += 1
        if matched != 1:
            if matched == 0 and first_error is not None:
                raise first_error
            raise ModelError(where, "args", "exactly one registered args shape")
    if "const" in schema and value != schema["const"]:
        raise ModelError(where, "value", repr(schema["const"]))
    expected = schema.get("type")
    if expected is not None and type(value) not in _JSON_TYPES[expected]:
        field = "args" if expected == "object" else "value"
        raise ModelError(where, field, "list" if expected == "array" else expected)
    if isinstance(value, dict):
        properties = schema.get("properties") or {}
        for field in schema.get("required") or []:
            if field not in value:
                raise ModelError(where, field, "present")
        if schema.get("additionalProperties") is False:
            extra = sorted(set(value) - set(properties))
            if extra:
                raise ModelError(where, extra[0], f"one of {sorted(properties)}")
        for key, item in value.items():
            if key in properties:
                _validate_json_schema(item, properties[key], f"{where}.{key}")
        return
    if isinstance(value, list):
        minimum = schema.get("minItems")
        if isinstance(minimum, int) and len(value) < minimum:
            raise ModelError(where, "value", f"at least {minimum} item")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(value):
                _validate_json_schema(item, item_schema, f"{where}[{index}]")
        return
    if isinstance(value, str):
        minimum = schema.get("minLength")
        if isinstance(minimum, int) and len(value) < minimum:
            raise ModelError(where, "value", "non-empty string" if minimum == 1 else f"at least {minimum} characters")
        if schema.get("format") == "date-time" and not _rfc3339(value):
            raise ModelError(where, "value", "an RFC 3339 instant")
        return
    if type(value) in (int, float):
        minimum = schema.get("minimum")
        if minimum is not None and value < minimum:
            raise ModelError(where, "value", f"at least {minimum}")


_RFC3339 = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(\.\d+)?(Z|[+-]\d{2}:\d{2})$"
)


def parse_rfc3339(value: str) -> datetime:
    """The same instant profile `_rfc3339` accepts, as an aware datetime."""
    if not _rfc3339(value):
        raise ModelError("as_of", "value", "an RFC 3339 instant")
    match = _RFC3339.fullmatch(value)
    year, month, day, hour, minute, second = (int(match.group(index)) for index in range(1, 7))
    fraction = match.group(7)
    micro = int((fraction[1:] + "000000")[:6]) if fraction else 0
    offset = match.group(8)
    if offset == "Z":
        zone = timezone.utc
    else:
        sign = 1 if offset[0] == "+" else -1
        zone = timezone(sign * timedelta(hours=int(offset[1:3]), minutes=int(offset[4:6])))
    leap = second == 60
    instant = datetime(year, month, day, hour, minute, 59 if leap else second, micro, zone)
    if leap:
        instant += timedelta(seconds=1)
    return instant


def _rfc3339(value: str) -> bool:
    """YYYY-MM-DDTHH:MM:SS with an optional fraction and Z or ±HH:MM."""
    match = _RFC3339.fullmatch(value)
    if match is None:
        return False
    year, month, day, hour, minute, second = (int(match.group(index)) for index in range(1, 7))
    if hour > 23 or minute > 59 or second > 60:
        return False
    if second == 60 and (hour != 23 or minute != 59):
        return False
    offset = match.group(8)
    if offset != "Z":
        off_hour, off_minute = int(offset[1:3]), int(offset[4:6])
        if off_hour > 23 or off_minute > 59:
            return False
    try:
        datetime(year, month, day)
    except ValueError:
        return False
    return True


def _safe_paths(args: dict, check: str) -> None:
    if isinstance(args.get("path"), str):
        _safe_rel(args["path"], check, "path")
    if isinstance(args.get("allowed_signers"), str):
        _safe_rel(args["allowed_signers"], check, "allowed_signers")
    paths = args.get("paths")
    if isinstance(paths, list):
        for index, item in enumerate(paths):
            if isinstance(item, str):
                _safe_rel(item, check, f"paths[{index}]")


def _validate_probe(probe: object, index: int) -> None:
    where = f"contents.probes[{index}]"
    if not isinstance(probe, dict):
        raise ModelError("contents", f"probes[{index}]", "object")
    kind = probe.get("kind")
    if kind not in PROBE_KINDS:
        raise ModelError("contents", f"probes[{index}].kind", "size, words, headers, token, pattern, or placeholder")
    allowed = {
        "size": {"kind", "bytes", "op"},
        "words": {"kind", "n", "op"},
        "headers": {"kind", "headers"},
        "token": {"kind"},
        "pattern": {"kind", "pattern"},
        "placeholder": {"kind"},
    }[kind]
    _reject_extra(probe, allowed, where)
    if kind == "size":
        if not isinstance(probe.get("bytes"), int) or isinstance(probe.get("bytes"), bool):
            raise ModelError(where, "bytes", "integer")
        if probe.get("op") not in OPS:
            raise ModelError(where, "op", "> >= < or <=")
    elif kind == "words":
        if not isinstance(probe.get("n"), int) or isinstance(probe.get("n"), bool):
            raise ModelError(where, "n", "integer")
        if probe.get("op") not in OPS:
            raise ModelError(where, "op", "> >= < or <=")
    elif kind == "headers":
        headers = probe.get("headers")
        if not isinstance(headers, list) or not headers:
            raise ModelError(where, "headers", "non-empty list of strings")
        for header_index, header in enumerate(headers):
            if not isinstance(header, str) or not header:
                raise ModelError(where, f"headers[{header_index}]", "string")
    elif kind == "pattern":
        if not isinstance(probe.get("pattern"), str) or not probe["pattern"]:
            raise ModelError(where, "pattern", "regular expression string")
