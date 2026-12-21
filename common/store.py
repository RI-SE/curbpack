"""Load and save Packs v2 JSON. Validation runs on the way in and the way out."""

from __future__ import annotations

from pathlib import Path

from common.errors import ModelError
from common.jsonio import read_json, write_json
from common.validate import (
    upgrade_stored_claim,
    validate_claim,
    validate_format_version,
    validate_pack,
    validate_requirement,
    validate_run_result,
)

CURRENT_FORMAT_VERSION = 1


def upgrade_format_0_to_1(document: dict) -> dict:
    """The only production step. It sets format_version to 1 and changes nothing else."""
    upgraded = dict(document)
    upgraded["format_version"] = CURRENT_FORMAT_VERSION
    return upgraded


PRODUCTION_FORMAT_STEPS = ((0, 1, upgrade_format_0_to_1),)


def apply_format_chain(document: dict, steps, *, floor: int = 0) -> dict:
    """Run one function per version, in order. A gap or a version below the floor is rejected.

    This does not write. Production passes PRODUCTION_FORMAT_STEPS. A test may pass
    its own steps; those steps are not registered here.
    """
    if not isinstance(document, dict):
        raise ModelError("document", "format_version", "object")
    version = document["format_version"] if "format_version" in document else 0
    if type(version) is not int:
        raise ModelError("document", "format_version", "an integer version this chain can read")
    if version < floor or version < 0:
        raise ModelError("document", "format_version", "a version at or above the floor")
    by_source: dict[int, tuple[int, object]] = {}
    for source, destination, function in steps:
        if type(source) is not int or destination != source + 1 or source in by_source:
            raise ModelError("document", "format_version", "the next step, with no gap")
        by_source[source] = (destination, function)
    if not by_source:
        return dict(document)
    highest = max(destination for destination, _function in by_source.values())
    if version > highest or version < min(by_source):
        raise ModelError("document", "format_version", "a version this chain can read")
    cursor = version
    while cursor < highest:
        found = by_source.get(cursor)
        if found is None:
            raise ModelError("document", "format_version", "the next step, with no gap")
        cursor = found[0]
    current = dict(document)
    while version < highest:
        destination, function = by_source[version]
        current = function(current)
        if not isinstance(current, dict) or current.get("format_version") != destination:
            raise ModelError("document", "format_version", "the version that step returns")
        version = destination
    return current


def stamp_saved_document(document: dict) -> dict:
    """Put format_version 1 on the validated document that save writes."""
    document["format_version"] = CURRENT_FORMAT_VERSION
    return document


def read_format_document(document: dict, object_name: str) -> tuple[dict, int, int]:
    """Return the current document, the version that was stored, and current_version.

    A missing format_version is version 0. This does not write.
    """
    validate_format_version(document, object_name)
    read_version = 0 if "format_version" not in document else document["format_version"]
    upgraded = apply_format_chain(document, PRODUCTION_FORMAT_STEPS)
    return upgraded, read_version, CURRENT_FORMAT_VERSION


def _safe_id(value: str, object_name: str) -> str:
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-")
    if not value or any(ch not in allowed for ch in value):
        raise ModelError(object_name, "id", "letters, digits, dot, underscore, or hyphen")
    return value


def _requirement_fields(document: dict) -> dict:
    return {key: value for key, value in document.items() if key != "format_version"}


def save_requirement(
    directory: Path, requirement: dict, *, published: bool = False, ask=None
) -> Path:
    """Write a Requirement file through Requirement. An unchanged file is left alone."""
    from models.pydantic.requirement import Requirement

    checked = validate_requirement(requirement, published=published)
    path = directory / f"{_safe_id(checked['id'], 'requirement')}.json"
    if path.is_file():
        model, _read_version, _current_version = read_requirement(path, published=False)
        if _requirement_fields(model.model_dump()) == _requirement_fields(checked):
            return path
        for name in Requirement.model_fields:
            if name in {"format_version", "signed"}:
                continue
            if name in checked:
                setattr(model, name, checked[name])
            elif name in model.model_fields_set:
                setattr(model, name, None)
                model.model_fields_set.discard(name)
        saved_signed = Requirement.saved_object(path).get("signed")
        if "signed" in checked and checked.get("signed") != saved_signed:
            model.signed = checked["signed"]
        elif model.signed is not None:
            model.signed = None
            model.model_fields_set.discard("signed")
        model.save(ask=ask)
        return path
    shaped = Requirement._shape(checked, sealed=False, published=published)
    model = Requirement.model_validate(shaped)
    model._set_private("_dirty", True)
    model._set_private("_upgraded", False)
    model.save(path)
    return path


def read_requirement(path: Path, *, published: bool = False):
    """Load a Requirement file as Requirement. Does not write.

    Returns (Requirement, stored_version, current_version). Callers that need a
    dict use load_requirement or model_dump().
    """
    from models.pydantic.requirement import Requirement

    model = Requirement.from_file(path, published=published)
    read_version = 0 if model.upgraded else CURRENT_FORMAT_VERSION
    return model, read_version, CURRENT_FORMAT_VERSION


def load_requirement(path: Path, *, published: bool = False) -> dict:
    from models.pydantic.requirement import Requirement

    read_requirement(path, published=published)
    return Requirement.saved_object(path)


def _pack_fields(document: dict) -> dict:
    return {key: value for key, value in document.items() if key != "format_version"}


def save_pack(directory: Path, pack: dict, *, sealed: bool = False) -> Path:
    """Write pack.json through Pack. An unchanged file is left alone."""
    from models.pydantic.pack import Pack

    checked = validate_pack(pack, sealed=sealed)
    path = directory / "pack.json"
    if path.is_file():
        model, _read_version, _current_version = read_pack(path, sealed=sealed)
        if _pack_fields(model.model_dump()) == _pack_fields(checked):
            return path
        for name in Pack.model_fields:
            if name == "format_version":
                continue
            if name in checked:
                setattr(model, name, checked[name])
            elif name in model.model_fields_set:
                setattr(model, name, None)
                model.model_fields_set.discard(name)
        model.save()
        return path
    shaped = Pack._shape(checked, sealed=sealed)
    model = Pack.model_validate(shaped)
    model._set_private("_dirty", True)
    model._set_private("_upgraded", False)
    model.save(path)
    return path


def read_pack(path: Path, *, sealed: bool = False):
    """Load pack.json as a Pack. Both validate_pack and Pack must accept the raw dict.

    Returns (Pack, stored_version, current_version). Does not write. Callers that
    need a dict use load_pack or model_dump().
    """
    from models.pydantic.pack import Pack

    model = Pack.from_file(path, sealed=sealed)
    read_version = 0 if model.upgraded else CURRENT_FORMAT_VERSION
    return model, read_version, CURRENT_FORMAT_VERSION


def load_pack(path: Path, *, sealed: bool = False) -> dict:
    model, _read_version, _current_version = read_pack(path, sealed=sealed)
    return model.model_dump()


def _claim_fields(document: dict) -> dict:
    return {key: value for key, value in document.items() if key != "format_version"}


def save_claim(directory: Path, claim: dict, *, ask=None) -> Path:
    """Write a Claim file through Claim. An unchanged file is left alone."""
    from models.pydantic.claim import Claim

    checked = validate_claim(claim)
    path = directory / f"{_safe_id(checked['id'], 'claim')}.json"
    if path.is_file():
        model, _read_version, _current_version = read_claim(path)
        if _claim_fields(model.model_dump()) == _claim_fields(checked):
            return path
        for name in Claim.model_fields:
            if name in {"format_version", "signed"}:
                continue
            if name in checked:
                setattr(model, name, checked[name])
            elif name in model.model_fields_set:
                setattr(model, name, None)
                model.model_fields_set.discard(name)
        saved_signed = Claim.saved_object(path).get("signed")
        if "signed" in checked and checked.get("signed") != saved_signed:
            model.signed = checked["signed"]
        elif model.signed is not None:
            model.signed = None
            model.model_fields_set.discard("signed")
        model.save(ask=ask)
        return path
    shaped = Claim._shape(checked, sealed=False)
    model = Claim.model_validate(shaped)
    model._set_private("_dirty", True)
    model._set_private("_upgraded", False)
    model.save(path)
    return path


def read_claim(path: Path, *, extra_checks: dict | None = None):
    """Load a Claim file as Claim. Does not write.

    Returns (Claim, stored_version, current_version). Callers that need a
    dict use load_claim or model_dump().
    """
    from models.pydantic.claim import Claim

    model = Claim.from_file(path, extra_checks=extra_checks)
    read_version = 0 if model.upgraded else CURRENT_FORMAT_VERSION
    return model, read_version, CURRENT_FORMAT_VERSION


def load_claim(path: Path, *, extra_checks: dict | None = None) -> dict:
    from models.pydantic.claim import Claim

    model, _read_version, _current_version = read_claim(path, extra_checks=extra_checks)
    saved = Claim.saved_object(path)
    if "checks" in saved:
        return saved
    return model.model_dump()


def load_claims(directory: Path, *, extra_checks: dict | None = None) -> list[dict]:
    if not directory.is_dir():
        return []
    claims = []
    for path in sorted(directory.glob("*.json")):
        claims.append(load_claim(path, extra_checks=extra_checks))
    return claims


def _run_result_fields(document: dict) -> dict:
    return {key: value for key, value in document.items() if key != "format_version"}


def save_run_result(path: Path, result: dict, *, ask=None) -> Path:
    """Write a run-result file through RunResult. An unchanged file is left alone."""
    from models.pydantic.run_result import RunResult

    checked = validate_run_result(result)
    path = Path(path)
    if path.is_file():
        model, _read_version, _current_version = read_run_result(path)
        if _run_result_fields(model.model_dump()) == _run_result_fields(checked):
            return path
        for name in RunResult.model_fields:
            if name == "format_version":
                continue
            if name in checked:
                setattr(model, name, checked[name])
            elif name in model.model_fields_set:
                setattr(model, name, None)
                model.model_fields_set.discard(name)
        model.save(ask=ask)
        return path
    shaped = RunResult._shape(checked, sealed=False)
    model = RunResult.model_validate(shaped)
    model._set_private("_dirty", True)
    model._set_private("_upgraded", False)
    model.save(path)
    return path


def read_run_result(path: Path):
    """Load a run result as RunResult. Does not write.

    Returns (RunResult, stored_version, current_version).
    """
    from models.pydantic.run_result import RunResult

    model = RunResult.from_file(path)
    read_version = 0 if model.upgraded else CURRENT_FORMAT_VERSION
    return model, read_version, CURRENT_FORMAT_VERSION


def load_run_result(path: Path) -> dict:
    model, _read_version, _current_version = read_run_result(path)
    return model.model_dump()


def load_pack_directory(root: Path) -> tuple[dict, list[dict]]:
    pack = load_pack(root / "pack.json")
    requirements = []
    for path in sorted(root.glob("*.json")):
        if path.name == "pack.json":
            continue
        requirements.append(load_requirement(path))
    for requirement in requirements:
        if requirement["pack_id"] != pack["id"]:
            raise ModelError(
                f"requirement {requirement['id']}",
                "pack_id",
                f"{pack['id']!r}",
            )
        if requirement.get("namespace") != pack.get("namespace"):
            raise ModelError(
                f"requirement {requirement['id']}",
                "namespace",
                f"{pack.get('namespace')!r}",
            )
    return pack, requirements
