"""Shape checks for Packs v2 objects.

A draft and a sealed object share this shape. `published=True` additionally
requires a publisher release: `signed` present, `origin` absent.
"""

from __future__ import annotations

from pathlib import Path, PureWindowsPath

from common.errors import ModelError

REQUIREMENT_FIELDS = {
    "id",
    "pack_id",
    "strength",
    "responsible",
    "applicability",
    "exceptions",
    "scope",
    "remediation_hint",
    "source",
    "references",
    "note",
    "discovery_hints",
    "origin",
    "signed",
    "namespace",
    "status",
    "format_version",
}

# Old PoC fields and fields packs2.md explicitly removed.
FORBIDDEN_REQUIREMENT_FIELDS = {
    "law_text",
    "search",
    "claim",
    "description",
    "expected",
    "severity",
    "statement",
    "limitations",
    "mandatory",
    "verification",
    "source_digest",
    "locus",
}

PACK_FIELDS = {
    "id",
    "name",
    "version",
    "namespace",
    "status",
    "description",
    "jurisdiction",
    "source",
    "origin",
    "sections",
    "signed",
    "format_version",
}

CLAIM_FIELDS = {
    "id",
    "requirement_id",
    "namespace",
    "pack_id",
    "requirement_digest",
    "source",
    "args",
    "description",
    "severity",
    "checks",
    "signed",
    "format_version",
}

FORBIDDEN_CLAIM_FIELDS = {"remediation", "expected", "settlement", "law_text", "search"}

SOURCE_FIELDS = {"framework", "instrument", "identifier", "edition", "language", "url"}
SOURCE_REQUIRED = ("framework", "instrument", "identifier", "language", "url")

STRENGTHS = {"MUST", "SHOULD", "MAY"}
SEVERITIES = {"high", "medium", "critical"}
STATUSES = {"draft", "reviewed"}


def pack_namespace(namespace_base: str, name: str) -> str:
    return f"{namespace_base}/{name}"


def pack_identity(pack: dict) -> tuple[str, str]:
    return (str(pack.get("namespace") or ""), str(pack.get("id") or ""))


def requirement_identity(requirement: dict) -> tuple[str, str, str]:
    return (
        str(requirement.get("namespace") or ""),
        str(requirement.get("pack_id") or ""),
        str(requirement.get("id") or ""),
    )


def _expect(object_name: str, field: str, expected: str) -> None:
    raise ModelError(object_name, field, expected)


def _require_dict(obj: object, object_name: str) -> dict:
    if not isinstance(obj, dict):
        _expect(object_name, "(root)", "object")
    return obj


def _nonempty_str(obj: dict, object_name: str, field: str, *, required: bool) -> None:
    if field not in obj:
        if required:
            _expect(object_name, field, "non-empty string")
        return
    value = obj[field]
    if not isinstance(value, str) or not value.strip():
        _expect(object_name, field, "non-empty string")


def _reject_unknown(obj: dict, object_name: str, allowed: set[str]) -> None:
    unknown = sorted(set(obj) - allowed)
    if unknown:
        _expect(object_name, unknown[0], f"one of {sorted(allowed)}")


def validate_format_version(obj: dict, object_name: str) -> None:
    if "format_version" not in obj:
        return
    value = obj["format_version"]
    if type(value) is not int or value != 1:
        _expect(object_name, "format_version", "1, or absent")


def validate_pack_format_version(obj: dict, object_name: str) -> None:
    if "format_version" not in obj:
        return
    value = obj["format_version"]
    if type(value) is not int or value not in (1, 2):
        _expect(object_name, "format_version", "1, 2, or absent")


def _validate_signed_block(obj: dict, object_name: str, *, required: bool) -> None:
    if "signed" not in obj:
        if required:
            _expect(object_name, "signed", "seal with at, name, and signature")
        return
    signed = obj["signed"]
    if not isinstance(signed, dict):
        _expect(object_name, "signed", "object")
    _reject_unknown(signed, f"{object_name}.signed", {"at", "name", "signature"})
    for field in ("at", "name", "signature"):
        _nonempty_str(signed, f"{object_name}.signed", field, required=True)


def _validate_source(source: object, object_name: str, *, require_edition: bool) -> None:
    if not isinstance(source, dict):
        _expect(object_name, "source", "object")
    _reject_unknown(source, f"{object_name}.source", SOURCE_FIELDS)
    for field in SOURCE_REQUIRED:
        _nonempty_str(source, f"{object_name}.source", field, required=True)
    if require_edition or "edition" in source:
        _nonempty_str(source, f"{object_name}.source", "edition", required=True)


def _string_list(value: object, object_name: str, field: str, *, allow_empty: bool = False) -> None:
    if not isinstance(value, list) or (not value and not allow_empty):
        _expect(object_name, field, "non-empty list of strings")
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            _expect(object_name, f"{field}[{index}]", "non-empty string")


def _validate_discovery_hints(hints: object, object_name: str) -> None:
    if not isinstance(hints, dict):
        _expect(object_name, "discovery_hints", "object")
    _reject_unknown(
        hints,
        f"{object_name}.discovery_hints",
        {"concepts", "path_hints", "sources", "expected_evidence"},
    )
    for field in ("concepts", "path_hints", "expected_evidence"):
        if field in hints:
            _string_list(hints[field], f"{object_name}.discovery_hints", field)
    if "sources" not in hints:
        return
    sources = hints["sources"]
    if not isinstance(sources, list) or not sources:
        _expect(object_name, "discovery_hints.sources", "non-empty list of source objects")
    for index, item in enumerate(sources):
        where = f"{object_name}.discovery_hints.sources[{index}]"
        if not isinstance(item, dict):
            _expect(object_name, f"discovery_hints.sources[{index}]", "object with source")
        _reject_unknown(item, where, {"source", "args"})
        _nonempty_str(item, where, "source", required=True)
        if "args" in item and not isinstance(item["args"], dict):
            _expect(object_name, f"discovery_hints.sources[{index}].args", "object")


def _validate_references(refs: object, object_name: str) -> None:
    if not isinstance(refs, list) or not refs:
        _expect(object_name, "references", "non-empty list")
    numbers = []
    for index, ref in enumerate(refs):
        where = f"{object_name}.references[{index}]"
        if not isinstance(ref, dict):
            _expect(object_name, f"references[{index}]", "object")
        _reject_unknown(ref, where, {"nr", "locator", "law_text"})
        if not isinstance(ref.get("nr"), int):
            _expect(object_name, f"references[{index}].nr", "integer")
        _nonempty_str(ref, where, "locator", required=True)
        _nonempty_str(ref, where, "law_text", required=True)
        numbers.append(ref["nr"])
    if numbers != list(range(1, len(numbers) + 1)):
        _expect(object_name, "references[].nr", "1, 2, 3, … in array order")


def _apply_status(obj: dict, object_name: str) -> None:
    if "status" not in obj:
        obj["status"] = "draft"
        return
    if obj["status"] not in STATUSES:
        _expect(object_name, "status", "draft or reviewed")


def _validate_origin(origin: object, object_name: str) -> None:
    if not isinstance(origin, dict):
        _expect(object_name, "origin", "object")
    _reject_unknown(origin, f"{object_name}.origin", {"namespace", "pack", "version", "requirement"})
    if "namespace" in origin:
        _nonempty_str(origin, f"{object_name}.origin", "namespace", required=True)
    _nonempty_str(origin, f"{object_name}.origin", "pack", required=True)
    _nonempty_str(origin, f"{object_name}.origin", "version", required=True)
    if "requirement" in origin:
        _nonempty_str(origin, f"{object_name}.origin", "requirement", required=True)


def validate_requirement(obj: object, *, published: bool = False) -> dict:
    requirement = _require_dict(obj, "requirement")
    name = f"requirement {requirement.get('id', '?')}"
    forbidden = sorted(set(requirement) & FORBIDDEN_REQUIREMENT_FIELDS)
    if forbidden:
        _expect(name, forbidden[0], "absent on a requirement")
    _reject_unknown(requirement, name, REQUIREMENT_FIELDS)
    validate_format_version(requirement, name)
    _nonempty_str(requirement, name, "id", required=True)
    _nonempty_str(requirement, name, "pack_id", required=True)
    _nonempty_str(requirement, name, "namespace", required=True)
    _apply_status(requirement, name)
    if "source" not in requirement:
        _expect(name, "source", "legal instrument")
    _validate_source(requirement["source"], name, require_edition=published)
    if "references" not in requirement:
        _expect(name, "references", "non-empty list")
    _validate_references(requirement["references"], name)
    if "strength" in requirement and requirement["strength"] not in STRENGTHS:
        _expect(name, "strength", "MUST, SHOULD, or MAY")
    for field in ("responsible", "applicability", "exceptions", "scope", "remediation_hint", "note"):
        if field in requirement:
            _nonempty_str(requirement, name, field, required=True)
    if "discovery_hints" in requirement:
        _validate_discovery_hints(requirement["discovery_hints"], name)
    if "origin" in requirement:
        if published:
            _expect(name, "origin", "absent on the publisher's requirement")
        _validate_origin(requirement["origin"], name)
    _validate_signed_block(requirement, name, required=published)
    return requirement


def validate_pack(obj: object, *, sealed: bool = False) -> dict:
    pack = _require_dict(obj, "pack")
    name = f"pack {pack.get('id', '?')}"
    _reject_unknown(pack, name, PACK_FIELDS)
    validate_pack_format_version(pack, name)
    _nonempty_str(pack, name, "id", required=True)
    _nonempty_str(pack, name, "version", required=True)
    _nonempty_str(pack, name, "namespace", required=True)
    _apply_status(pack, name)
    for field in ("name", "description", "jurisdiction"):
        if field in pack:
            _nonempty_str(pack, name, field, required=True)
    if "sections" in pack:
        sections = pack["sections"]
        if not isinstance(sections, list):
            _expect(name, "sections", "a list of section ids")
        for index, entry in enumerate(sections):
            if not isinstance(entry, dict):
                _expect(name, "sections", "a list of section ids")
            _reject_unknown(entry, f"{name}.sections[{index}]", {"id"})
            section_id = entry.get("id")
            if not isinstance(section_id, str) or not section_id.strip():
                _expect(name, "sections", "a list of section ids")
    elif pack.get("format_version") == 2:
        _expect(name, "sections", "a list of section ids")
    if "origin" in pack:
        _validate_origin(pack["origin"], name)
    if "source" in pack:
        source = pack["source"]
        if not isinstance(source, dict):
            _expect(name, "source", "object")
        _reject_unknown(source, f"{name}.source", {"framework", "instrument", "url"})
        for field in source:
            _nonempty_str(source, f"{name}.source", field, required=True)
    _validate_signed_block(pack, name, required=sealed)
    return pack


def upgrade_stored_claim(document: object, *, extra_checks: dict | None = None) -> dict | None:
    """Turn a retired `{check, args}` file into a Packs v2 claim.

    Returns None when the document is already the current shape. The current
    shape stays strict: `validate_claim` still rejects a top-level `check`.
    """
    if not isinstance(document, dict) or "checks" in document:
        return None
    check = document.get("check")
    if not isinstance(check, str) or not check.strip():
        return None
    check_args = document.get("args") if isinstance(document.get("args"), dict) else {}
    path = ""
    single = check_args.get("path")
    if isinstance(single, str) and single.strip():
        path = single.strip()
    else:
        paths = check_args.get("paths")
        if isinstance(paths, list) and paths and isinstance(paths[0], str) and paths[0].strip():
            path = paths[0].strip()
    claim_id = document.get("id")
    requirement_id = document.get("requirement_id")
    if not isinstance(claim_id, str) or not isinstance(requirement_id, str):
        return None
    source = document.get("source")
    if not isinstance(source, str) or not source.strip():
        source = "git" if check in {"fresh", "owned"} else "documents"
    description = document.get("description")
    if not isinstance(description, str) or not description.strip():
        description = path or check
    upgraded = {
        "id": claim_id,
        "requirement_id": requirement_id,
        "source": source,
        "args": {"path": path} if path else dict(check_args),
        "description": description,
        "checks": [{"check": check, "args": dict(check_args)}],
    }
    if isinstance(document.get("severity"), str) and document["severity"]:
        upgraded["severity"] = document["severity"]
    for field in ("namespace", "pack_id", "requirement_digest"):
        value = document.get(field)
        if isinstance(value, str) and value.strip():
            upgraded[field] = value
    return validate_claim(upgraded, extra_checks=extra_checks)


def validate_claim(obj: object, *, extra_checks: dict | None = None) -> dict:
    claim = _require_dict(obj, "claim")
    name = f"claim {claim.get('id', '?')}"
    forbidden = sorted(set(claim) & FORBIDDEN_CLAIM_FIELDS)
    if forbidden:
        _expect(name, forbidden[0], "absent on a claim")
    _reject_unknown(claim, name, CLAIM_FIELDS)
    validate_format_version(claim, name)
    _nonempty_str(claim, name, "id", required=True)
    _nonempty_str(claim, name, "requirement_id", required=True)
    for field in ("namespace", "pack_id", "requirement_digest"):
        _nonempty_str(claim, name, field, required=True)
    _nonempty_str(claim, name, "source", required=True)
    _nonempty_str(claim, name, "description", required=True)
    if not isinstance(claim.get("args"), dict):
        _expect(name, "args", "object")
    checks = claim.get("checks")
    if not isinstance(checks, list):
        _expect(name, "checks", "a list of check entries")
    from checks.schema import validate_check_args

    for index, item in enumerate(checks):
        where = f"{name}.checks[{index}]"
        if not isinstance(item, dict):
            _expect(name, f"checks[{index}]", "object with check and args")
        _reject_unknown(item, where, {"check", "args"})
        _nonempty_str(item, where, "check", required=True)
        if not isinstance(item.get("args"), dict):
            _expect(name, f"checks[{index}].args", "object")
        validate_check_args(item["check"], item["args"], extra_checks=extra_checks)
    if "severity" in claim and claim["severity"] not in SEVERITIES:
        _expect(name, "severity", "high, medium, or critical")
    _validate_signed_block(claim, name, required=False)
    return claim


CURBPACK_CONFIG_FIELDS = {
    "packs",
    "exclude_requirements",
    "requirements",
    "search_hints",
    "packs_dir",
    "claims_dir",
    "results_dir",
    "reports_dir",
    "namespace_base",
    "format_version",
}


def read_curbpack(path: Path):
    """Load curbpack.json as CurbpackConfig. Does not write.

    Returns (CurbpackConfig, stored_version, current_version). Callers that need a
    dict use load_curbpack or model_dump().
    """
    from common.store import CURRENT_FORMAT_VERSION
    from models.pydantic.curbpack import CurbpackConfig

    model = CurbpackConfig.from_file(path)
    read_version = 0 if model.upgraded else CURRENT_FORMAT_VERSION
    return model, read_version, CURRENT_FORMAT_VERSION


def load_curbpack(path: Path) -> dict:
    model, _read_version, _current_version = read_curbpack(path)
    return model.model_dump()


def save_curbpack(path: Path, document: dict, *, do_upgrade: bool = False):
    """Write curbpack.json through CurbpackConfig. Returns the CurbpackConfig."""
    from models.pydantic.curbpack import CurbpackConfig

    checked = validate_curbpack_config(document)
    path = Path(path)
    shaped = CurbpackConfig._shape(checked, sealed=False)
    return CurbpackConfig.write_mapping(
        path,
        shaped,
        do_upgrade=do_upgrade,
        loader=lambda: CurbpackConfig.from_file(path),
    )


def validate_curbpack_config(obj: object) -> dict:
    config = _require_dict(obj, "curbpack.json")
    # Keep the original field diagnostic for configurations without the extension.
    fields = CURBPACK_CONFIG_FIELDS
    if "check_configs" in config:
        fields = fields | {"check_configs"}
        _string_list(config["check_configs"], "curbpack.json", "check_configs", allow_empty=True)
        for relative in config["check_configs"]:
            path = PureWindowsPath(relative)
            if path.anchor or ".." in path.parts or "\0" in relative:
                _expect("curbpack.json", "check_configs", f"a repository-relative path, not {relative!r}")
    _reject_unknown(config, "curbpack.json", fields)
    validate_format_version(config, "curbpack.json")
    _string_list(config.get("packs"), "curbpack.json", "packs", allow_empty=True)
    if "exclude_requirements" in config and "requirements" in config:
        _expect("curbpack.json", "requirements", "absent when exclude_requirements is set")
    if "exclude_requirements" in config:
        _string_list(config["exclude_requirements"], "curbpack.json", "exclude_requirements")
    if "requirements" in config:
        _string_list(config["requirements"], "curbpack.json", "requirements")
    if "search_hints" not in config:
        _expect("curbpack.json", "search_hints", "object")
    _validate_search_hints(config["search_hints"])
    for field in ("packs_dir", "claims_dir", "results_dir", "reports_dir"):
        _relative_dir(config.get(field), field)
    _nonempty_str(config, "curbpack.json", "namespace_base", required=True)
    return config


def _relative_dir(value: object, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        _expect("curbpack.json", field, "a relative directory")
    if value.startswith(("/", "\\")) or ".." in value.split("/"):
        _expect("curbpack.json", field, "a relative directory")


def _validate_search_hints(hints: object) -> None:
    if not isinstance(hints, dict):
        _expect("curbpack.json", "search_hints", "object")
    _reject_unknown(hints, "curbpack.json.search_hints", {"sources", "exclude_path_globs", "prefer_path_globs"})
    if "sources" in hints:
        sources = hints["sources"]
        if not isinstance(sources, list):
            _expect("curbpack.json", "search_hints.sources", "list of source objects")
        for index, item in enumerate(sources):
            if not isinstance(item, dict):
                _expect("curbpack.json", f"search_hints.sources[{index}]", "object with source")
            _reject_unknown(item, f"curbpack.json.search_hints.sources[{index}]", {"source", "args"})
            _nonempty_str(item, f"curbpack.json.search_hints.sources[{index}]", "source", required=True)
            if "args" in item and not isinstance(item["args"], dict):
                _expect("curbpack.json", f"search_hints.sources[{index}].args", "object")
    for field in ("exclude_path_globs", "prefer_path_globs"):
        if field in hints:
            if not isinstance(hints[field], list):
                _expect("curbpack.json", f"search_hints.{field}", "list of strings")
            for index, item in enumerate(hints[field]):
                if not isinstance(item, str):
                    _expect("curbpack.json", f"search_hints.{field}[{index}]", "string")


def validate_run_result(obj: object) -> dict:
    result = _require_dict(obj, "run result")
    _reject_unknown(
        result,
        "run result",
        {"commit", "worktree", "packs", "tool", "tool_version", "claims", "format_version"},
    )
    validate_format_version(result, "run result")
    has_commit = "commit" in result
    has_worktree = "worktree" in result
    if has_commit != has_worktree:
        _expect("run result", "worktree", "present together with commit, or both omitted")
    if has_commit:
        _nonempty_str(result, "run result", "commit", required=True)
        if result["worktree"] not in ("clean", "dirty"):
            _expect("run result", "worktree", "clean or dirty")
    _nonempty_str(result, "run result", "tool", required=True)
    _nonempty_str(result, "run result", "tool_version", required=True)
    packs = result.get("packs")
    if not isinstance(packs, list):
        _expect("run result", "packs", "list")
    for index, pack in enumerate(packs):
        if not isinstance(pack, dict):
            _expect("run result", f"packs[{index}]", "object")
        _reject_unknown(pack, f"run result.packs[{index}]", {"id", "version", "digest"})
        for field in ("id", "version", "digest"):
            _nonempty_str(pack, f"run result.packs[{index}]", field, required=True)
    rows = result.get("claims")
    if not isinstance(rows, list):
        _expect("run result", "claims", "list")
    for index, row in enumerate(rows):
        _validate_run_row(row, index)
    return result


def _validate_run_row(row: object, index: int) -> None:
    where = f"run result.claims[{index}]"
    if not isinstance(row, dict):
        _expect("run result", f"claims[{index}]", "object")
    binding_fields = {
        "namespace",
        "pack_id",
        "requirement_id",
        "requirement_digest",
        "binding",
        "actual_digest",
    }
    _reject_unknown(row, where, {"id", "digest", "status", "checks"} | binding_fields)
    for field in ("id", "digest", "status"):
        _nonempty_str(row, where, field, required=True)
    status = row.get("status")
    if status not in ("pass", "fail", "skipped"):
        _expect("run result", f"claims[{index}].status", "pass, fail, or skipped")
    recorded = set(row) & binding_fields
    if recorded:
        required = {"namespace", "pack_id", "requirement_id", "requirement_digest", "binding"}
        if not required <= recorded:
            _expect("run result", f"claims[{index}].binding", "the Requirement identity, digest, and binding")
        for field in ("namespace", "pack_id", "requirement_id", "requirement_digest"):
            _nonempty_str(row, where, field, required=True)
        if row.get("binding") not in ("match", "stale", "missing"):
            _expect("run result", f"claims[{index}].binding", "match, stale, or missing")
        if row.get("binding") == "missing":
            if "actual_digest" in row:
                _expect("run result", f"claims[{index}].actual_digest", "absent when binding is missing")
        else:
            _nonempty_str(row, where, "actual_digest", required=True)
    checks = row.get("checks")
    if not isinstance(checks, list) or not checks:
        _expect("run result", f"claims[{index}].checks", "one result per configured check")
    for check_index, item in enumerate(checks):
        _validate_check_result(item, index, check_index)


def _validate_check_result(item: object, claim_index: int, check_index: int) -> None:
    where = f"run result.claims[{claim_index}].checks[{check_index}]"
    if not isinstance(item, dict):
        _expect("run result", f"claims[{claim_index}].checks[{check_index}]", "object")
    _reject_unknown(item, where, {"index", "check", "args", "status", "detail", "remediation_hint"})
    if item.get("index") != check_index:
        _expect("run result", f"claims[{claim_index}].checks[{check_index}].index", str(check_index))
    _nonempty_str(item, where, "check", required=True)
    if not isinstance(item.get("args"), dict):
        _expect("run result", f"claims[{claim_index}].checks[{check_index}].args", "object")
    status = item.get("status")
    if status not in ("pass", "fail", "skipped"):
        _expect("run result", f"claims[{claim_index}].checks[{check_index}].status", "pass, fail, or skipped")
    if status == "pass" and "detail" in item:
        _expect("run result", f"claims[{claim_index}].checks[{check_index}].detail", "absent when status is pass")
    if status in ("fail", "skipped") and (not isinstance(item.get("detail"), str) or not item["detail"].strip()):
        _expect("run result", f"claims[{claim_index}].checks[{check_index}].detail", "non-empty string")
    if status != "fail" and "remediation_hint" in item:
        _expect(
            "run result",
            f"claims[{claim_index}].checks[{check_index}].remediation_hint",
            "absent unless status is fail",
        )
    if "remediation_hint" in item:
        _nonempty_str(item, where, "remediation_hint", required=True)
