"""Studio settings view-model and POST. The URL stays on the old server."""

from __future__ import annotations

from typing import TYPE_CHECKING

from common.errors import ModelError
from discovery.studio import (
    created_studio_config,
    editor_values,
    effective_studio,
    project_from_form,
    save_project_studio,
    save_user_studio,
    studio_file,
    user_from_form,
    user_studio_file,
)
from models.pydantic.studio import CurbpackStudioConfig

if TYPE_CHECKING:
    from app.server import Workspace


def _home(ws: Workspace):
    return getattr(ws, "studio_home", None)


def _studio_model(ws: Workspace, query: dict) -> dict:
    from app.server import _door_chrome, _registered_repo_path

    door = _door_chrome(ws, query)
    repo_id = str(door.get("repo_id") or "")
    home = _home(ws)
    user_path = user_studio_file(home)
    user_present = user_path.is_file()
    repo = None
    project_present = False
    project_path = ""
    if repo_id:
        repo = _registered_repo_path(ws, repo_id)
        project_path = str(studio_file(repo).resolve())
        project_present = studio_file(repo).is_file()
    loaded = CurbpackStudioConfig.load(repo, home)
    user_raw = loaded.user.model_dump() if loaded.user is not None else created_studio_config()
    project = loaded.project
    chosen = effective_studio(repo, home)
    sends = bool(chosen.pop("api_key_for_call"))
    chosen["model"]["api_key"]["value"] = "" if user_raw.get("model", {}).get("api_key") in (None, "") else str(user_raw["model"]["api_key"])
    return {
        "door": door,
        "user_values": editor_values(user_raw if isinstance(user_raw, dict) else created_studio_config()),
        "user_present": user_present,
        "user_path": str(user_path),
        "project": project if isinstance(project, dict) else {},
        "project_present": project_present,
        "project_path": project_path,
        "effective": chosen,
        "sends_api_key": sends,
    }


def _save_studio(ws: Workspace, form: dict) -> str | bytes:
    from urllib.parse import quote

    from app.server import _registered_repo_path, _sync_open_repo
    from app.studio_page import studio_upgrade_ask_html
    from studio.upgrade import confirm_upgrade_from_form, form_upgrade_answer, upgrade_blocked

    repo_id = _sync_open_repo(ws, form)
    if not repo_id:
        raise ModelError("studio", "repo", "a chosen repository")
    action = (form.get("action") or [""])[0].strip()
    repo = _registered_repo_path(ws, repo_id)
    quoted = quote(repo_id, safe="")
    if action == "save_user":
        home = _home(ws)
        loaded = CurbpackStudioConfig.load(repo, home)
        if loaded.user is None:
            save_user_studio(user_from_form(form), home)
            return f"/studio?repo={quoted}&saved=user"
        saved = loaded.save_user(
            user_from_form(form),
            do_upgrade=confirm_upgrade_from_form(form),
        )
        blocked = upgrade_blocked(saved, form)
        if blocked == "ask":
            return studio_upgrade_ask_html(form)
        if blocked == "declined" or form_upgrade_answer(form) == "revert":
            return f"/studio?repo={quoted}"
        return f"/studio?repo={quoted}&saved=user"
    if action == "save_project":
        save_project_studio(repo, project_from_form(form))
        return f"/studio?repo={quoted}&saved=project"
    return f"/studio?repo={quoted}"
