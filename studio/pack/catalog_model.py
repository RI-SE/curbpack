"""Pack sections view-model and catalog POST. The URL stays on the old server."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from common.errors import ModelError
from common.store import load_pack_directory
from requirements.catalog import (
    add_section,
    ensure_catalog,
    find_document,
    load_catalog,
    list_formex_adapter_choices,
    make_id,
    save_catalog,
)
from requirements.workspace import selected_copy

if TYPE_CHECKING:
    from app.server import Workspace


def _requirement_section(requirement: dict) -> str:
    from app.server import _requirement_locators

    locators = _requirement_locators(requirement)
    return locators[0] if locators else ""


def _sections_with_requirements(requirements: list[dict], section_ids: list[str]) -> list[str]:
    from app.server import _locator_section, _requirement_locators

    found: list[str] = []
    seen: set[str] = set()
    for requirement in requirements:
        if not isinstance(requirement, dict):
            continue
        for locator in _requirement_locators(requirement):
            section_id = _locator_section(locator, section_ids)
            if not section_id or section_id in seen:
                continue
            seen.add(section_id)
            found.append(section_id)
    return found


def _sections_named_by_locators(requirements: list[dict]) -> list[str]:
    """Section names written in locator when the pack has no adapter."""
    names = []
    seen = set()
    for requirement in requirements:
        if not isinstance(requirement, dict):
            continue
        section_id = _requirement_section(requirement)
        if not section_id or section_id in seen:
            continue
        seen.add(section_id)
        names.append(section_id)
    return sorted(names)


def _pack_has_requirements(pack_dir: Path) -> bool:
    return any(path.name != "pack.json" for path in pack_dir.glob("*.json"))


def _repo_pack_sections_model(ws: Workspace, query: dict, pack_id: str) -> dict:
    """Sections of a pack named in curbpack.json. Not a registered_sources document."""
    from app.server import (
        _adapter_for_url,
        _adapter_section_ids,
        _catalog_job,
        _catalog_message,
        _door_path_fields,
        _listed_repos,
        _load_adapter,
        _locate_repo_pack,
    )

    repo_id = (query.get("repo") or [""])[0].strip()
    located = _locate_repo_pack(ws, pack_id, repo_id)
    if located is None:
        raise ModelError("catalog", "document", f"a known document, not {pack_id}")
    found_repo, pack_dir, pack = located
    source = pack.get("source") if isinstance(pack.get("source"), dict) else {}
    url = str(source.get("url") or "")
    adapter = _adapter_for_url(url)
    if adapter is None:
        _adapter_dir, adapter = _load_adapter("manual")
    document = {
        "id": pack_id,
        "name": str(pack.get("name") or pack_id),
        "official_name": str(source.get("instrument") or ""),
        "url": url,
        "adapter_id": str(adapter.get("id") or ""),
        "repo_id": found_repo,
    }
    ready_sections = [
        section
        for section in adapter.get("sections") or []
        if isinstance(section, dict)
        and section.get("ready") is True
        and section.get("in_scope") is True
    ]
    ready_ids = {str(section.get("id") or "") for section in ready_sections}
    manual = adapter.get("id") == "manual"
    from models.pydantic.pack import derive_pack_sections

    with_requirements = {
        str(entry.get("id") or "")
        for entry in derive_pack_sections(pack, pack_dir)
        if isinstance(entry, dict)
    }
    shown: set[str] = set()
    sources: list[dict] = []
    for entry in pack.get("sections") or []:
        if not isinstance(entry, dict):
            continue
        section_id = str(entry.get("id") or "")
        if not section_id or section_id in shown:
            continue
        shown.add(section_id)
        extractable = section_id in ready_ids
        sources.append(
            {
                "adapter_id": str(adapter.get("id") or ""),
                "source_id": make_id("section", section_id) if manual else f"{adapter.get('id')}-{section_id}",
                "section_id": section_id,
                "url": url,
                "extract_enabled": extractable,
                "section_ready": True if extractable else (None if manual else False),
                "source_format": adapter.get("source_format") or "",
                "document_id": pack_id,
                "pack_dir": str(pack_dir.resolve()),
                "copies": [],
                "repo_id": found_repo,
                "edit_repo": found_repo if section_id in with_requirements else "",
                "edit_pack": pack_id if section_id in with_requirements else "",
                "edit_section": section_id if section_id in with_requirements else "",
                "signed_count": None,
                "unsigned_count": None,
            }
        )
    legal = adapter.get("source") if isinstance(adapter, dict) and isinstance(adapter.get("source"), dict) else {}
    adapters = []
    if adapter is not None:
        adapters.append(
            {
                "id": adapter.get("id"),
                "instrument": legal.get("instrument") or adapter.get("id"),
                "url": url,
                "sections": [
                    section for section in ready_sections if str(section.get("id") or "") not in shown
                ],
            }
        )
    return {
        "document": document,
        "sources": sources,
        "adapters": adapters,
        "repos": _listed_repos(ws),
        "repo_id": found_repo,
        "repo_pack": True,
        "edit_repo": "",
        "edit_pack": "",
        "job": _catalog_job(ws, query),
        "message": _catalog_message(query, added="Section added."),
        "error": (query.get("error") or [""])[0],
        "upgrade_ask": _pack_section_upgrade_ask_form(query),
        **_door_path_fields(ws, found_repo),
    }


def _catalog_model(ws: Workspace, query: dict, document_id: str) -> dict:
    from app.server import (
        _catalog_job,
        _catalog_message,
        _door_path_fields,
        _formex_sources,
        _listed_repos,
        _locate_repo_pack,
        _registered_sources,
        _shown_pack_dir,
        _sync_open_repo,
    )

    repo_id = _sync_open_repo(ws, query)
    if not repo_id:
        return {
            "document": {},
            "sources": [],
            "adapters": [],
            "repos": _listed_repos(ws),
            "repo_id": "",
            "job": None,
            "message": "",
            "error": "",
        }
    if _locate_repo_pack(ws, document_id, repo_id) is not None:
        return _repo_pack_sections_model(ws, query, document_id)
    catalog = ensure_catalog(ws.root)
    document = find_document(catalog, document_id)
    if document is None:
        return _repo_pack_sections_model(ws, query, document_id)
    adapter_id = str(document.get("adapter_id") or "")
    adapters = []
    for item in list_formex_adapter_choices():
        if item.get("id") != adapter_id:
            continue
        adapters.append(
            {
                **item,
                "sections": [
                    section
                    for section in item.get("sections") or []
                    if section.get("ready") and section.get("in_scope")
                ],
            }
        )
    sources = [
        row for row in _registered_sources(ws) if row.get("document_id") == document_id
    ]
    pack_id = ""
    for item in _formex_sources():
        if item.get("id") == adapter_id:
            pack_id = str(item.get("pack_id") or "")
            break
    pack_dir = ""
    if pack_id:
        chosen = selected_copy(ws.root, pack_id)
        pack_dir = _shown_pack_dir(ws, pack_id, chosen)
    for row in sources:
        row["pack_dir"] = pack_dir
    document = dict(document)
    document["repo_id"] = repo_id
    return {
        "document": document,
        "sources": sources,
        "adapters": adapters,
        "repos": _listed_repos(ws),
        "repo_id": repo_id,
        "job": _catalog_job(ws, query),
        "message": _catalog_message(query, added="Section added."),
        "error": (query.get("error") or [""])[0],
        **_door_path_fields(ws, repo_id),
    }


def _add_catalog_section(ws: Workspace, form: dict) -> str:
    from urllib.parse import quote

    from app.server import _locate_repo_pack

    document_id = (form.get("document_id") or [""])[0].strip()
    section_id = (form.get("section_id") or [""])[0]
    repo_id = (form.get("repo") or [""])[0].strip()
    if _locate_repo_pack(ws, document_id, repo_id) is not None:
        asked = _add_pack_section(ws, document_id, repo_id, section_id, form)
        if asked:
            return asked
    else:
        catalog = load_catalog(ws.root)
        if find_document(catalog, document_id) is None:
            asked = _add_pack_section(ws, document_id, repo_id, section_id, form)
            if asked:
                return asked
        else:
            add_section(
                catalog,
                document_id=document_id,
                section_id=section_id,
            )
            save_catalog(ws.root, catalog)
    located = f"document={quote(document_id, safe='')}&added=1"
    if repo_id:
        located += f"&repo={quote(repo_id, safe='')}"
    return f"/requirements?{located}"


def _pack_section_upgrade_ask_form(query: dict) -> str:
    if (query.get("upgrade_ask") or [""])[0] != "1":
        return ""
    from html import escape

    fields = []
    for name in ("document_id", "repo", "adapter_id", "section_id"):
        value = (query.get(name) or [""])[0]
        fields.append(f'<input type="hidden" name="{name}" value="{escape(value, quote=True)}">')
    return (
        "<p>This pack is an older format. Save it in the current format?</p>"
        '<form method="post" action="/requirements/catalog">'
        + "".join(fields)
        + '<label><input type="checkbox" name="stop_asking" value="1"> '
        "Do not ask again in this Studio process</label>"
        '<p class="actions">'
        '<button type="submit" name="upgrade" value="1">Save in the current format</button>'
        '<button type="submit" name="upgrade" value="0" class="secondary">Do not save</button>'
        '<button type="submit" name="revert" value="1" class="secondary">Revert</button>'
        "</p></form>"
    )


def _add_pack_section(
    ws: Workspace, pack_id: str, repo_id: str, section_id: str, form: dict | None = None
) -> str:
    """Add a section on the loaded Pack. Does not write a Requirement."""
    from urllib.parse import urlencode

    from app.server import _adapter_for_url, _locate_repo_pack
    from models.pydantic.pack import Pack
    from studio.upgrade import form_upgrade_answer, save_confirmed, still_needs_upgrade

    section_id = (section_id or "").strip()
    if not section_id:
        raise ModelError("pack", "section_id", "a section id")
    located = _locate_repo_pack(ws, pack_id, repo_id)
    if located is None:
        raise ModelError("pack", "id", f"a pack named in curbpack.json, not {pack_id}")
    _repo_id, pack_dir, pack = located
    source = pack.get("source") if isinstance(pack.get("source"), dict) else {}
    url = str(source.get("url") or "")
    adapter = _adapter_for_url(url)
    if adapter is None:
        raise ModelError("pack", "adapter", "an adapter for this pack")
    match = next(
        (
            item
            for item in adapter.get("sections") or []
            if isinstance(item, dict)
            and item.get("id") == section_id
            and item.get("ready") is True
            and item.get("in_scope") is True
        ),
        None,
    )
    if match is None:
        raise ModelError("pack", "section_id", "a section that can be extracted")
    loaded = Pack.from_file(pack_dir / "pack.json")
    current = [dict(entry) for entry in (loaded.sections or []) if isinstance(entry, dict)]
    if not any(str(entry.get("id") or "") == section_id for entry in current):
        loaded.sections = current + [{"id": section_id}]
    save_confirmed(loaded, form=form)
    if form_upgrade_answer(form) == "revert":
        reverted = {"document": pack_id}
        if repo_id:
            reverted["repo"] = repo_id
        return "/requirements?" + urlencode(reverted)
    if still_needs_upgrade(loaded):
        asked = {
            "document": pack_id,
            "document_id": pack_id,
            "repo": repo_id,
            "adapter_id": str(adapter.get("id") or ""),
            "section_id": section_id,
            "upgrade_ask": "1",
        }
        if form_upgrade_answer(form) == "no":
            asked.pop("upgrade_ask")
        return "/requirements?" + urlencode(asked)
    return ""
