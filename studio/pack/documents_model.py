"""Pack sources view-model, curbpack POST, and pack-document POST. The URL stays on the old server."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from curbcheck.api import _pack_version_dir, claims_dir, packs_dir, reports_dir, results_dir
from common.errors import ModelError
from common.jsonio import read_json, write_json
from common.store import load_pack
from discovery.door import created_curbpack, set_open_repo
from discovery.repos import load_repos
from requirements.catalog import list_formex_adapter_choices, make_document_id
from requirements.extract.adapter import list_adapters

if TYPE_CHECKING:
    from app.server import Workspace


def _documents_model(ws: Workspace, query: dict) -> dict:
    from app.server import (
        _adapter_for_url,
        _catalog_job,
        _catalog_message,
        _registered_repo_path,
        _sync_open_repo,
    )

    repos = [
        row
        for row in (load_repos(ws.root).get("repos") or [])
        if isinstance(row, dict) and isinstance(row.get("id"), str)
    ]
    repo_id = _sync_open_repo(ws, query)
    documents: list[dict] = []
    curbpack_file = ""
    directory = ""
    claims_directory = ""
    file_absent = False
    no_claims = False
    config: dict = {}
    if repo_id:
        repo = _registered_repo_path(ws, repo_id)
        config_path = repo / "curbpack.json"
        curbpack_file = str(config_path.resolve()) if config_path.is_file() else str(config_path)
        if not config_path.is_file():
            file_absent = True
        else:
            from common.validate import load_curbpack

            config = load_curbpack(config_path)
            packs_root = packs_dir(repo, config)
            directory = str(packs_root.resolve())
            claims_root = claims_dir(repo, config)
            claims_directory = str(claims_root.resolve())
            no_claims = not claims_root.is_dir() or not any(claims_root.glob("*.json"))
            for pack_id in config["packs"]:
                try:
                    pack_dir = _pack_version_dir(packs_root, pack_id)
                except ModelError:
                    documents.append(
                        {
                            "id": pack_id,
                            "name": pack_id,
                            "namespace": "",
                            "missing": True,
                            "adapter_id": "manual",
                            "extract_enabled": False,
                            "pack_dir": str((packs_root / pack_id).resolve()),
                            "repo_id": repo_id,
                        }
                    )
                    continue
                pack_file = pack_dir / "pack.json"
                pack = load_pack(pack_file)
                source = pack.get("source") if isinstance(pack, dict) else {}
                if not isinstance(source, dict):
                    source = {}
                if not isinstance(pack, dict):
                    pack = {}
                url = str(source.get("url") or "")
                adapter = _adapter_for_url(url)
                documents.append(
                    {
                        "id": pack_id,
                        "name": str(pack.get("name") or pack_id),
                        "namespace": str(pack.get("namespace") or ""),
                        "official_name": str(source.get("instrument") or ""),
                        "url": url,
                        "adapter_id": str(adapter.get("id") or "") if adapter else "manual",
                        "extract_enabled": adapter is not None,
                        "pack_dir": str(pack_dir.resolve()),
                        "repo_id": repo_id,
                    }
                )
    from urllib.parse import quote

    from studio.format_prompt import compatibility_forms

    candidates = []
    if repo_id and curbpack_file and Path(curbpack_file).is_file():
        candidates.append(
            {
                "path": Path(curbpack_file),
                "kind": "curbpack",
                "fields": {"repo": repo_id},
                "label": "curbpack.json",
            }
        )
    dialog_defaults = created_curbpack() if file_absent else config
    return {
        "format_prompt": compatibility_forms(
            candidates,
            next_path=f"/requirements?repo={quote(repo_id)}" if repo_id else "/requirements",
        ),
        "documents": documents,
        "repos": repos,
        "repo_id": repo_id,
        "curbpack_file": curbpack_file,
        "packs_dir_value": str(dialog_defaults.get("packs_dir") or ""),
        "claims_dir_value": str(dialog_defaults.get("claims_dir") or ""),
        "results_dir_value": str(dialog_defaults.get("results_dir") or ""),
        "reports_dir_value": str(dialog_defaults.get("reports_dir") or ""),
        "directory": directory,
        "claims_dir": claims_directory,
        "results_dir": str(results_dir(_registered_repo_path(ws, repo_id), config)) if repo_id and config else "",
        "reports_dir": str(reports_dir(_registered_repo_path(ws, repo_id), config)) if repo_id and config else "",
        "file_absent": file_absent,
        "no_claims": no_claims,
        "curbpack_fields": config if config else created_curbpack(),
        "show_curbpack_dialog": file_absent or (query.get("curbpack") or [""])[0] == "edit",
        "adapters": list_formex_adapter_choices(),
        "edit_adapters": _edit_adapter_choices(),
        "workspace_root": str(ws.root.resolve()),
        "job": _catalog_job(ws, query),
        "message": _catalog_message(query, added="Pack added."),
        "error": (query.get("error") or [""])[0],
        "upgrade_ask": _curbpack_upgrade_ask_form(query) or _upgrade_ask_form(query),
    }


def _upgrade_ask_form(query: dict) -> str:
    if (query.get("upgrade_ask") or [""])[0] != "1":
        return ""
    if (query.get("curbpack_ask") or [""])[0] == "1":
        return ""
    fields = []
    for name in ("repo", "pack", "name", "official_name", "url", "adapter_id"):
        value = (query.get(name) or [""])[0]
        fields.append(
            f'<input type="hidden" name="{name}" value="{html_escape(value)}">'
        )
    hidden = "".join(fields)
    return (
        '<form method="post" action="/requirements/documents">'
        '<input type="hidden" name="action" value="update">'
        f"{hidden}"
        '<label><input type="checkbox" name="stop_asking" value="1"> '
        "Do not ask again in this Studio process</label>"
        '<p class="actions">'
        '<button type="submit" name="upgrade" value="1">Save in the current format</button>'
        '<button type="submit" name="upgrade" value="0" class="secondary">Do not save</button>'
        '<button type="submit" name="revert" value="1" class="secondary">Revert</button>'
        "</p></form>"
    )


def html_escape(value: str) -> str:
    from html import escape

    return escape(value, quote=True)


def _edit_adapter_choices() -> list[dict]:
    """Adapters a pack row can switch to. Manual Content is added by the dialog."""
    rows = []
    for item in list_adapters():
        if str(item.get("id") or "") == "manual":
            continue
        legal = item.get("source") if isinstance(item.get("source"), dict) else {}
        url = str(legal.get("url") or "")
        if not url:
            continue
        rows.append(
            {
                "id": item.get("id"),
                "instrument": str(legal.get("instrument") or item.get("id") or ""),
                "url": url,
            }
        )
    return rows


def _curbpack_upgrade_ask_form(query: dict) -> str:
    if (query.get("upgrade_ask") or [""])[0] != "1":
        return ""
    if (query.get("curbpack_ask") or [""])[0] != "1":
        return ""
    action = (query.get("action") or ["save"])[0]
    post = "/requirements/documents" if action == "add" else "/requirements/curbpack"
    names = (
        ("repo", "action", "name", "official_name", "url", "adapter_id")
        if action == "add"
        else (
            "repo",
            "action",
            "packs",
            "exclude_requirements",
            "packs_dir",
            "claims_dir",
            "results_dir",
            "reports_dir",
            "namespace_base",
            "search_hints",
        )
    )
    fields = []
    for name in names:
        value = (query.get(name) or [""])[0]
        fields.append(
            f'<input type="hidden" name="{name}" value="{html_escape(value)}">'
        )
    hidden = "".join(fields)
    return (
        f'<form method="post" action="{post}">'
        f"{hidden}"
        "<p>This curbpack.json is an older format. Save it in the current format?</p>"
        '<label><input type="checkbox" name="stop_asking" value="1"> '
        "Do not ask again in this Studio process</label>"
        '<p class="actions">'
        '<button type="submit" name="upgrade" value="1">Save in the current format</button>'
        '<button type="submit" name="upgrade" value="0" class="secondary">Do not save</button>'
        '<button type="submit" name="revert" value="1" class="secondary">Revert</button>'
        "</p></form>"
    )


def _curbpack_save_declined(form: dict) -> bool:
    from models.pydantic import base as document_base

    if document_base._SESSION_DECLINE:
        return True
    return (form.get("upgrade") or [""])[0].strip() == "0" or (
        form.get("revert") or [""]
    )[0].strip() == "1"


def _save_curbpack(ws: Workspace, form: dict) -> str:
    from urllib.parse import quote, urlencode

    from app.server import _registered_repo_path
    from models.pydantic import base as document_base

    repo_id = (form.get("repo") or [""])[0].strip()
    if not repo_id:
        raise ModelError("curbpack.json", "repo", "a chosen repository")
    set_open_repo(ws.root, repo_id)
    if (form.get("action") or [""])[0].strip() == "save":
        repo = _registered_repo_path(ws, repo_id)
        path = repo / "curbpack.json"
        before = path.read_bytes() if path.is_file() else b""
        ask = None
        if document_base._ASK is None:
            ask = _upgrade_ask_from_form(form)
        _save_curbpack_form(repo, form, ask=ask)
        wrote = path.is_file() and path.read_bytes() != before
        if before and not wrote and not _curbpack_save_declined(form):
            asked = {
                "repo": repo_id,
                "upgrade_ask": "1",
                "curbpack_ask": "1",
                "action": "save",
                "packs": (form.get("packs") or [""])[0],
                "exclude_requirements": (form.get("exclude_requirements") or [""])[0],
                "packs_dir": (form.get("packs_dir") or [""])[0],
                "claims_dir": (form.get("claims_dir") or [""])[0],
                "results_dir": (form.get("results_dir") or [""])[0],
                "reports_dir": (form.get("reports_dir") or [""])[0],
                "namespace_base": (form.get("namespace_base") or [""])[0],
                "search_hints": (form.get("search_hints") or [""])[0],
            }
            return "/requirements?" + urlencode(asked)
    return f"/requirements?repo={quote(repo_id)}"


def _save_curbpack_form(repo: Path, form: dict, *, ask=None) -> None:
    from common.validate import load_curbpack, save_curbpack

    packs = [
        item.strip()
        for item in ((form.get("packs") or [""])[0]).split(",")
        if item.strip()
    ]
    exclude = [
        item.strip()
        for item in ((form.get("exclude_requirements") or [""])[0]).split(",")
        if item.strip()
    ]
    hints_raw = (form.get("search_hints") or [""])[0]
    try:
        hints = json.loads(hints_raw) if hints_raw.strip() else created_curbpack()["search_hints"]
    except json.JSONDecodeError:
        raise ModelError("curbpack.json", "search_hints", "JSON object")
    document: dict = {
        "packs": packs,
        "search_hints": hints,
        "packs_dir": (form.get("packs_dir") or [""])[0].strip(),
        "claims_dir": (form.get("claims_dir") or [""])[0].strip(),
        "results_dir": (form.get("results_dir") or [""])[0].strip(),
        "reports_dir": (form.get("reports_dir") or [""])[0].strip(),
        "namespace_base": (form.get("namespace_base") or [""])[0].strip(),
    }
    path = repo / "curbpack.json"
    if path.is_file():
        loaded = load_curbpack(path)
        if "requirements" in loaded and not exclude:
            document["requirements"] = loaded["requirements"]
        if "check_configs" in loaded:
            document["check_configs"] = loaded["check_configs"]
    if exclude:
        document["exclude_requirements"] = exclude
        document.pop("requirements", None)
    save_curbpack(path, document, ask=ask)


def _save_pack_document(ws: Workspace, form: dict) -> str:
    from urllib.parse import quote

    repo_id = (form.get("repo") or [""])[0].strip()
    if not repo_id:
        raise ModelError("pack", "repo", "a chosen repository")
    pack_fields = dict(
        name=(form.get("name") or [""])[0],
        official_name=(form.get("official_name") or [""])[0],
        url=(form.get("url") or [""])[0],
        adapter_id=(form.get("adapter_id") or [""])[0],
    )
    if (form.get("action") or [""])[0].strip() == "update":
        saved = _update_pack_info(
            ws,
            repo_id,
            (form.get("pack") or [""])[0],
            form=form,
            **pack_fields,
        )
        declined = (form.get("upgrade") or [""])[0].strip() == "0" or (
            form.get("revert") or [""]
        )[0].strip() == "1"
        if not saved and declined:
            return f"/requirements?repo={quote(repo_id)}"
        if not saved:
            from urllib.parse import urlencode

            asked = {
                "repo": repo_id,
                "upgrade_ask": "1",
                "pack": (form.get("pack") or [""])[0],
                "name": pack_fields["name"],
                "official_name": pack_fields["official_name"],
                "url": pack_fields["url"],
                "adapter_id": pack_fields["adapter_id"],
            }
            return "/requirements?" + urlencode(asked)
        return f"/requirements?repo={quote(repo_id)}&updated=1"
    added = _add_pack_to_repo(ws, repo_id, form=form, **pack_fields)
    declined = (form.get("upgrade") or [""])[0].strip() == "0" or (
        form.get("revert") or [""]
    )[0].strip() == "1"
    if not added and declined:
        return f"/requirements?repo={quote(repo_id)}"
    if not added:
        from urllib.parse import urlencode

        asked = {
            "repo": repo_id,
            "upgrade_ask": "1",
            "curbpack_ask": "1",
            "action": "add",
            "name": pack_fields["name"],
            "official_name": pack_fields["official_name"],
            "url": pack_fields["url"],
            "adapter_id": pack_fields["adapter_id"],
        }
        return "/requirements?" + urlencode(asked)
    return f"/requirements?repo={quote(repo_id)}&added=1"


def _add_pack_to_repo(
    ws: Workspace,
    repo_id: str,
    *,
    name: str,
    official_name: str,
    url: str,
    adapter_id: str = "",
    form: dict | None = None,
) -> bool:
    from app.server import _adapter_for_url, _registered_repo_path, _write_curbpack
    from common.validate import pack_namespace, validate_pack
    from models.pydantic.pack import Pack
    from requirements.extract.pipeline import draft_pack

    repo = _registered_repo_path(ws, repo_id)
    config_path = repo / "curbpack.json"
    if not config_path.is_file():
        raise ModelError("curbpack.json", "repo", "a curbpack.json in the chosen repository")
    from common.validate import load_curbpack

    checked = load_curbpack(config_path)
    wanted = (adapter_id or "").strip()
    inferred = _adapter_for_url(url.strip()) if url.strip() else None
    if wanted and (inferred is None or str(inferred.get("id") or "") != wanted):
        raise ModelError("pack", "adapter", "the adapter that matches this URL")
    pack_id = make_document_id(name)
    pack_dir = packs_dir(repo, checked) / pack_id / draft_pack()["version"]
    if (pack_dir / "pack.json").is_file():
        raise ModelError("pack", "id", f"a new pack, not existing {pack_id}")
    pack: dict = {
        "id": pack_id,
        "name": name.strip(),
        "version": draft_pack()["version"],
        "namespace": pack_namespace(checked["namespace_base"], name.strip()),
        "status": "draft",
    }
    source = {}
    if official_name.strip():
        source["instrument"] = official_name.strip()
    if url.strip():
        source["url"] = url.strip()
    if source:
        pack["source"] = source
    checked_pack = validate_pack(pack)
    packs = [item for item in checked.get("packs") or [] if isinstance(item, str)]
    packs_changed = pack_id not in packs
    if packs_changed:
        packs.append(pack_id)
        from models.pydantic import base as document_base

        path = repo / "curbpack.json"
        before = path.read_bytes() if path.is_file() else b""
        ask = None
        if document_base._ASK is None:
            ask = _upgrade_ask_from_form(form or {})
        _write_curbpack(repo, packs, ask=ask)
        wrote = path.is_file() and path.read_bytes() != before
        if before and not wrote:
            return False
    pack_dir.mkdir(parents=True, exist_ok=True)
    model = Pack.model_validate(Pack._shape(checked_pack, sealed=False))
    model._set_private("_dirty", True)
    model._set_private("_upgraded", False)
    model.save(pack_dir / "pack.json")
    return True


def _update_pack_info(
    ws: Workspace,
    repo_id: str,
    pack_id: str,
    *,
    name: str,
    official_name: str,
    url: str,
    adapter_id: str = "",
    form: dict | None = None,
) -> bool:
    """Write name and source on an existing pack.json. Does not add a field for the adapter."""
    from app.server import _adapter_for_url, _locate_repo_pack
    from common.store import read_pack
    from models.pydantic import base as document_base

    located = _locate_repo_pack(ws, (pack_id or "").strip(), repo_id)
    if located is None:
        raise ModelError("pack", "id", f"a pack named in curbpack.json, not {pack_id}")
    _chosen, pack_dir, _listed = located
    pack, _read_version, _current_version = read_pack(pack_dir / "pack.json")
    wanted = (adapter_id or "").strip()
    cleaned_url = "" if wanted == "manual" else url.strip()
    inferred = _adapter_for_url(cleaned_url) if cleaned_url else None
    if wanted and wanted != "manual" and (
        inferred is None or str(inferred.get("id") or "") != wanted
    ):
        raise ModelError("pack", "adapter", "the adapter that matches this URL")
    if name.strip():
        pack.name = name.strip()
    source = dict(pack.source) if isinstance(pack.source, dict) else {}
    official = official_name.strip()
    if official:
        source["instrument"] = official
    else:
        source.pop("instrument", None)
    if cleaned_url:
        source["url"] = cleaned_url
    else:
        source.pop("url", None)
    if source:
        pack.source = source
    elif pack.source is not None:
        pack.source = None
        pack.model_fields_set.discard("source")
    ask = None
    if document_base._ASK is None:
        ask = _upgrade_ask_from_form(form or {})
    pack.save(ask=ask)
    return not pack.dirty


def _upgrade_ask_from_form(form: dict):
    answer = (form.get("upgrade") or [""])[0].strip()
    stop = (form.get("stop_asking") or [""])[0].strip() == "1"
    revert = (form.get("revert") or [""])[0].strip() == "1"

    def ask(dialog: dict) -> dict:
        if answer == "1":
            return {"upgrade": True, "stop_asking": stop, "revert": False}
        if answer == "0":
            return {
                "upgrade": False,
                "stop_asking": stop,
                "revert": revert and bool(dialog.get("can_revert")),
            }
        return {}

    return ask
