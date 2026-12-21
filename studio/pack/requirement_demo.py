"""Demo requirement GET, save, publish, and pack seal. The URLs stay on the old server."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from studio.pack.requirement_page import requirement_page
from common.errors import ModelError
from common.keystore import load_or_create_key
from common.store import load_requirement, save_requirement
from requirements.editing import apply_edits, publish_requirement, seal_pack_directory
from workflow import snapshot

if TYPE_CHECKING:
    from app.server import Workspace


def _require_demo_requirement(ws: Workspace) -> Path:
    """Legacy Annex VII.3 sample pack used by /requirement and discovery demo steps."""
    path = ws.requirement_path()
    if path.is_file():
        return path
    raise ModelError(
        "demo pack",
        "CRA-ANNEX-VII-RISK.json",
        "a prepared sample under packs/cra-baseline/ "
        "(use Prepare sample workspace on the cover), "
        "or open Requirements catalog for dated extracts from regulation adapters",
    )


def _demo_requirement(ws: Workspace, query: dict | None = None) -> bytes:
    query = query or {}
    requirement = load_requirement(_require_demo_requirement(ws))
    reading = snapshot(ws.root)["requirement_reading"]
    message = ""
    if (query.get("upgrade_ask") or [""])[0]:
        message = "This requirement is an older format. Save it in the current format?"
    elif (query.get("saved") or [""])[0]:
        message = "Saved."
    elif (query.get("published") or [""])[0]:
        message = "Published."
    return requirement_page(requirement, reading, message=message, query=query)


def edits_for_requirement(requirement: dict, form: dict) -> dict:
    from app.server import _lines

    source = dict(requirement["source"])
    edition = (form.get("edition") or [""])[0].strip()
    if edition:
        source["edition"] = edition
    else:
        source.pop("edition", None)
    hints = {
        "concepts": _lines((form.get("concepts") or [""])[0]),
        "path_hints": _lines((form.get("path_hints") or [""])[0]),
        "expected_evidence": _lines((form.get("expected_evidence") or [""])[0]),
    }
    sources = [{"source": item} for item in _lines((form.get("sources") or [""])[0])]
    if sources:
        hints["sources"] = sources
    hints = {key: value for key, value in hints.items() if value}
    return {
        "source": source,
        "remediation_hint": (form.get("remediation_hint") or [""])[0].strip(),
        "note": (form.get("note") or [""])[0].strip(),
        "discovery_hints": hints,
    }


def _save_demo_requirement(ws: Workspace, form: dict) -> str | bytes:
    path = _require_demo_requirement(ws)
    current = load_requirement(path)
    edited = apply_edits(current, edits_for_requirement(current, form))
    from studio.pack.requirement_editor import _requirement_ask_from_form

    before = path.read_bytes()
    save_requirement(ws.pack, edited, ask=_requirement_ask_from_form(form))
    from studio.pack.requirement_editor import _upgrade_save_declined

    wrote = path.read_bytes() != before
    declined = _upgrade_save_declined(form)
    if not wrote and edited != current and declined:
        return "/requirement"
    if not wrote and edited != current:
        asked = {
            key: list(values)
            for key, values in form.items()
            if key not in {"upgrade", "stop_asking", "revert"}
        }
        asked["upgrade_ask"] = ["1"]
        return _demo_requirement(ws, asked)
    return "/requirement?saved=1"


def _publish_demo_requirement(ws: Workspace, form: dict) -> str | bytes:
    from app.server import _now

    name = (form.get("name") or [""])[0].strip()
    private, _public = load_or_create_key(ws.keys, name)
    path = _require_demo_requirement(ws)
    current = load_requirement(path)
    published = publish_requirement(current, name=name, private_key=private, at=_now())
    from studio.pack.requirement_editor import _requirement_ask_from_form

    before = path.read_bytes()
    save_requirement(
        ws.pack, published, published=True, ask=_requirement_ask_from_form(form)
    )
    from studio.pack.requirement_editor import _upgrade_save_declined

    wrote = path.read_bytes() != before
    declined = _upgrade_save_declined(form)
    if not wrote and declined:
        return "/requirement"
    if not wrote:
        asked = {
            key: list(values)
            for key, values in form.items()
            if key not in {"upgrade", "stop_asking", "revert"}
        }
        asked["upgrade_ask"] = ["1"]
        asked["publish_ask"] = ["1"]
        return _demo_requirement(ws, asked)
    return "/requirement?published=1"


def _seal_demo_pack(ws: Workspace, form: dict) -> str:
    from app.server import _now

    name = (form.get("name") or [""])[0].strip()
    private, _public = load_or_create_key(ws.keys, name)
    if not (ws.pack / "pack.json").is_file():
        raise ModelError(
            "demo pack",
            "pack.json",
            "a prepared sample under packs/cra-baseline/ "
            "(use Prepare sample workspace on the cover)",
        )
    path = ws.pack / "pack.json"
    before = path.read_bytes()
    seal_pack_directory(ws.pack, name=name, private_key=private, at=_now())
    if path.read_bytes() == before:
        raise ModelError(
            "pack",
            "upgrade",
            "an answer before this older pack is saved",
        )
    return "/requirement?sealed=1"
