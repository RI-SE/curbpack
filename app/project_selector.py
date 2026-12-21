"""Project page: choose, add, create, and edit the open product repository."""

from __future__ import annotations

import html
from pathlib import Path

from app.pages import page
from checks.defaults import created_curbpack
from common.errors import ModelError
from common.jsonio import read_json, write_json
from common.validate import load_curbpack, save_curbpack
from discovery.door import open_repo_id, save_directory_fields, set_open_repo
from discovery.repos import add_repo, find_repo, load_repos, resolve_repo_path, save_repos


def ensure_repos_populated(workspace: Path) -> dict:
    """When product_repos.json is missing or empty, scan for curbpack.json.

    Looks at immediate children of the workspace and of its parent (siblings).
    """
    data = load_repos(workspace)
    repos = data.get("repos") or []
    if repos:
        return data
    ws = workspace.resolve()
    roots = [ws]
    # Skip looking into parent dirs for now! 
    #  parent = ws.parent
    #  if parent != ws and parent.is_dir():
    #   roots.append(parent) 
    changed = False
    seen: set[str] = set()
    for root in roots:
        if not root.is_dir():
            continue
        for child in sorted(root.iterdir(), key=lambda item: item.name.lower()):
            if not child.is_dir() or child.name.startswith("."):
                continue
            resolved = child.resolve()
            if resolved == ws or str(resolved) in seen:
                continue
            if not (resolved / "curbpack.json").is_file():
                continue
            seen.add(str(resolved))
            try:
                add_repo(workspace, data, name=child.name, path=str(resolved))
                changed = True
            except ModelError:
                continue
    if changed:
        save_repos(workspace, data)
    return data


def project_model(workspace: Path, *, message: str = "", error: str = "") -> dict:
    data = ensure_repos_populated(workspace)
    repos = [row for row in (data.get("repos") or []) if isinstance(row, dict)]
    repo_id = open_repo_id(workspace) or ""
    editor = {
        "repo_id": repo_id,
        "file_absent": False,
        "packs_dir_value": "",
        "claims_dir_value": "",
        "results_dir_value": "",
        "reports_dir_value": "",
        "curbpack_file": "",
        "path": "",
        "name": "",
    }
    load_error = ""
    if repo_id:
        row = find_repo(data, repo_id) or {}
        editor["name"] = str(row.get("name") or repo_id)
        editor["path"] = str(row.get("path") or "")
        repo = resolve_repo_path(workspace, str(row.get("path") or ""))
        config_path = repo / "curbpack.json"
        editor["curbpack_file"] = str(config_path.resolve())
        if not config_path.is_file():
            editor["file_absent"] = True
            defaults = created_curbpack()
            editor["packs_dir_value"] = str(defaults["packs_dir"])
            editor["claims_dir_value"] = str(defaults["claims_dir"])
            editor["results_dir_value"] = str(defaults["results_dir"])
            editor["reports_dir_value"] = str(defaults["reports_dir"])
        else:
            from common.validate import load_curbpack

            try:
                config = load_curbpack(config_path)
            except (ModelError, OSError, ValueError) as exc:
                load_error = str(exc)
                config = {}
            editor["packs_dir_value"] = str(config.get("packs_dir") or "")
            editor["claims_dir_value"] = str(config.get("claims_dir") or "")
            editor["results_dir_value"] = str(config.get("results_dir") or "")
            editor["reports_dir_value"] = str(config.get("reports_dir") or "")
    return {
        "repos": repos,
        "repo_id": repo_id,
        "editor": editor,
        "message": message,
        "error": error or load_error,
    }


def project_page(model: dict) -> bytes:
    repos = model.get("repos") or []
    repo_id = str(model.get("repo_id") or "")
    rows = []
    for row in repos:
        if not isinstance(row, dict):
            continue
        row_id = str(row.get("id") or "")
        name = str(row.get("name") or row_id)
        path = str(row.get("path") or "")
        current = " current" if row_id and row_id == repo_id else ""
        rows.append(
            "<tr class=\"project-row"
            + current
            + "\">"
            f"<td>{html.escape(name)}</td>"
            f"<td><code>{html.escape(path)}</code></td>"
            "<td>"
            f'<form method="post" action="/project" class="inline">'
            f'<input type="hidden" name="action" value="select">'
            f'<input type="hidden" name="repo_id" value="{html.escape(row_id)}">'
            '<button type="submit">Select</button>'
            "</form>"
            "</td>"
            "</tr>"
        )
    table = (
        "<p class=\"muted\">No projects registered yet. Add one below, or place a "
        "<code>curbpack.json</code> in a sibling of the workspace and reload.</p>"
        if not rows
        else (
            "<table><thead><tr><th>Name</th><th>Path</th><th></th></tr></thead><tbody>"
            + "".join(rows)
            + "</tbody></table>"
        )
    )
    flash = _flash(str(model.get("message") or ""), str(model.get("error") or ""))
    notice = str(model.get("release_notice") or "")
    body = f"""
<h1>Project</h1>
{notice}
<p class="muted">Choose the product repository Studio works in. Paths come from that
repository's <code>curbpack.json</code>.</p>
{flash}
<div class="card">
<h2>Registered projects</h2>
{table}
</div>
<div class="card">
<h2>Add project</h2>
<form method="post" action="/project">
<input type="hidden" name="action" value="add">
<label>Name <input type="text" name="name" required autocomplete="off"></label>
<label>Path <input type="text" name="path" required autocomplete="off" placeholder="/absolute/or/relative/path"></label>
<p class="actions"><button type="submit">Add</button></p>
</form>
</div>
"""
    return page("Project", body, crumbs=[("/project", "Project")])


def _project_ask_from_form(form: dict):
    from models.pydantic import base as document_base

    if document_base._ASK is not None:
        return None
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


def _project_save_declined(form: dict) -> bool:
    from models.pydantic import base as document_base

    if document_base._SESSION_DECLINE:
        return True
    return (form.get("upgrade") or [""])[0].strip() == "0" or (
        form.get("revert") or [""]
    )[0].strip() == "1"


def _project_upgrade_ask_html(form: dict) -> bytes:
    hidden = []
    for key in ("action", "repo_id", "packs_dir", "claims_dir", "results_dir", "reports_dir"):
        value = (form.get(key) or [""])[0]
        hidden.append(
            f'<input type="hidden" name="{html.escape(key)}" value="{html.escape(value, quote=True)}">'
        )
    body = (
        "<h1>Project</h1>"
        "<p>This curbpack.json is an older format. Save it in the current format?</p>"
        '<form method="post" action="/project">'
        + "".join(hidden)
        + '<label><input type="checkbox" name="stop_asking" value="1"> '
        "Do not ask again in this Studio process</label>"
        '<p class="actions">'
        '<button type="submit" name="upgrade" value="1">Save in the current format</button>'
        '<button type="submit" name="upgrade" value="0" class="secondary">Do not save</button>'
        '<button type="submit" name="revert" value="1" class="secondary">Revert</button>'
        "</p></form>"
    )
    return page("Project", body, crumbs=[("/project", "Project")])


def handle_project_post(workspace: Path, form: dict) -> str | bytes:
    """Apply a /project POST. Returns redirect location or an upgrade ask page."""
    action = (form.get("action") or [""])[0].strip()
    if action == "select":
        repo_id = (form.get("repo_id") or [""])[0].strip()
        set_open_repo(workspace, repo_id)
        row = find_repo(load_repos(workspace), repo_id) or {}
        repo = resolve_repo_path(workspace, str(row.get("path") or ""))
        if not (repo / "curbpack.json").is_file():
            return "/project"
        return "/home"
    if action == "add":
        data = load_repos(workspace)
        add_repo(
            workspace,
            data,
            name=(form.get("name") or [""])[0],
            path=(form.get("path") or [""])[0],
        )
        save_repos(workspace, data)
        new_id = str((data.get("repos") or [])[-1].get("id") or "")
        if new_id:
            set_open_repo(workspace, new_id)
        return "/project?added=1"
    if action in {"create", "save"}:
        repo_id = (form.get("repo_id") or [""])[0].strip()
        if not repo_id:
            raise ModelError("project", "repo_id", "a chosen repository")
        row = find_repo(load_repos(workspace), repo_id)
        if row is None:
            raise ModelError("project", "repo_id", "a registered repository")
        set_open_repo(workspace, repo_id)
        repo = resolve_repo_path(workspace, str(row.get("path") or ""))
        packs_dir = (form.get("packs_dir") or [""])[0].strip()
        claims_dir = (form.get("claims_dir") or [""])[0].strip()
        results_dir = (form.get("results_dir") or [""])[0].strip()
        reports_dir = (form.get("reports_dir") or [""])[0].strip()
        config_path = repo / "curbpack.json"
        if action == "create" or not config_path.is_file():
            document = created_curbpack(
                packs_dir=packs_dir or created_curbpack()["packs_dir"],
                claims_dir=claims_dir or created_curbpack()["claims_dir"],
                results_dir=results_dir or created_curbpack()["results_dir"],
                reports_dir=reports_dir or created_curbpack()["reports_dir"],
            )
            from common.validate import save_curbpack

            save_curbpack(config_path, document)
        else:
            before = config_path.read_bytes()
            save_directory_fields(
                repo,
                packs_dir=packs_dir,
                claims_dir=claims_dir,
                results_dir=results_dir,
                reports_dir=reports_dir,
                ask=_project_ask_from_form(form),
            )
            wrote = config_path.is_file() and config_path.read_bytes() != before
            if before and not wrote and not _project_save_declined(form):
                return _project_upgrade_ask_html(form)
            if before and not wrote:
                return "/project"
        return "/project?saved=1"
    if action == "cancel":
        return "/project"
    raise ModelError("project", "action", "select, add, create, save, or cancel")


def _flash(message: str, error: str) -> str:
    parts = []
    if error:
        parts.append(f'<p class="err">{html.escape(error)}</p>')
    if message:
        parts.append(f'<p class="ok">{html.escape(message)}</p>')
    return "".join(parts)
