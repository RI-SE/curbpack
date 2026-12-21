"""Consolidate view-model and merge. The URL stays on the old server."""

from __future__ import annotations

from typing import TYPE_CHECKING

from common.errors import ModelError
from requirements.consolidate import apply_consolidation, suggest_consolidations
from requirements.workspace import load_working_copy, selected_copy

if TYPE_CHECKING:
    from app.server import Workspace


def _saved_digest(directory, requirement_id: str) -> str:
    from models.pydantic.requirement import Requirement

    return Requirement.saved_digest(directory / f"{requirement_id}.json")


def _consolidate_model(ws: Workspace, query: dict | None = None) -> dict:
    from app.server import _active_adapter

    adapter = _active_adapter(ws)
    directory = selected_copy(ws.root, adapter["pack_id"])
    query = query or {}
    if directory is None:
        return {"suggestions": [], "requirements": [], "digests": {}, "query": query}
    _pack, requirements = load_working_copy(directory)
    return {
        "suggestions": suggest_consolidations(directory),
        "requirements": requirements,
        "digests": {
            item["id"]: _saved_digest(directory, item["id"]) for item in requirements
        },
        "query": query,
    }


def _apply_consolidation_form(ws: Workspace, form: dict) -> str | bytes:
    from app.server import _active_adapter

    adapter = _active_adapter(ws)
    directory = selected_copy(ws.root, adapter["pack_id"])
    if directory is None:
        raise ModelError("working copy", "timestamp", "a selected working copy")
    ids = form.get("ids") or []
    digest_ids = form.get("digest_id") or []
    digest_values = form.get("digest_value") or []
    if len(digest_ids) != len(digest_values):
        raise ModelError("requirement", "version", "a digest for each selected requirement")
    locators = form.get("ref_locator") or []
    texts = form.get("ref_law_text") or []
    from studio.pack.pages import consolidate_page
    from studio.pack.requirement_editor import (
        _requirement_do_upgrade,
        _upgrade_save_declined,
    )

    try:
        apply_consolidation(
            directory,
            ids,
            (form.get("retained_id") or [""])[0],
            {"note": (form.get("note") or [""])[0].strip()},
            [{"locator": locator, "law_text": text} for locator, text in zip(locators, texts)],
            digests=dict(zip(digest_ids, digest_values)),
            do_upgrade=_requirement_do_upgrade(form),
        )
    except ModelError as exc:
        if exc.field == "upgrade":
            if _upgrade_save_declined(form):
                return "/requirements/consolidate"
            asked = {
                key: list(values)
                for key, values in form.items()
                if key not in {"upgrade", "stop_asking", "revert"}
            }
            asked["upgrade_ask"] = ["1"]
            return consolidate_page(_consolidate_model(ws, asked))
        raise
    return "/requirements/consolidate?merged=1"
