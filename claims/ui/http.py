"""Researcher routes. The server dispatches here and does not search or write Claims."""

from __future__ import annotations

from pathlib import Path

from claims.bind import (
    create_configured_claims,
    read_claim,
    read_claims,
    rebind,
    rebind_requirement,
    suggest_claim_id,
    write_claim,
)
from studio.claim.impl.bind import source_overlap
from claims.ui.coverage import covered_paths, load_run
from common.errors import CheckError, ModelError
from discovery.feedback import add_finding, dismiss_why, load_feedback, save_check, save_vote
from discovery.jobs import CURBPACK_COPY, latest_job
from discovery.present import overview_rows, signing_label
from discovery.door import pack_display_name, repo_claims_dir, selected_pack_requirements
from discovery.studio import researcher_mode
from discovery.repos import find_repo, load_repos, resolve_repo_path
from discovery.search import read_source_text
from requirements.workspace import load_working_copy, resolve_copy_ref, select_working_copy
from studio.claim import researcher


def handle_get(root: Path, path: str, query: dict, *, sources: list, trust: dict) -> bytes | None:
    if path == "/discover/claims":
        context = _context(root, query, sources)
        rows = overview_rows(
            context["requirements"],
            context["job"],
            context["feedback"],
            context["claims"],
            repo=context["repo"],
            trust=trust,
            claims_dir=context["claims_dir"],
        )
        gap = _one(query, "gap") == "1"
        if gap:
            claimed = {
                claim.get("requirement_id")
                for claim in context["claims"]
                if isinstance(claim, dict)
            }
            rows = [row for row in rows if row.get("id") not in claimed]
        model = {**_ids(context), "rows": rows, "gap": gap, "researcher_mode": researcher_mode(context["repo"])}
        return_to = _safe_review_return(_one(query, "return_to"))
        if return_to:
            model["return_to"] = return_to
        return researcher.overview_page(model)
    if not path.startswith("/discover/claims/"):
        return None
    requirement_id, kind = _split(path)
    context = _context(root, query, sources)
    requirement = _requirement(context, requirement_id)
    if kind == "file":
        file_path = _one(query, "path")
        model = {**_ids(context), "requirement_id": requirement_id, "path": file_path}
        return_to = _safe_review_return(_one(query, "return_to"))
        if return_to:
            model["return_to"] = return_to
        try:
            model["body"] = read_source_text(context["repo"], file_path)
        except ModelError as exc:
            model["error"] = str(exc)
            return researcher.file_page(model)
        candidate = _candidate(context, requirement_id, file_path)
        model["excerpt"] = str((candidate or {}).get("excerpt") or "")
        model["model_excerpt"] = str((candidate or {}).get("model_excerpt") or "")
        return researcher.file_page(model)
    model = _with_signing(context, requirement, query, trust)
    if _one(query, "from") == "review":
        model["covered_paths"] = sorted(
            covered_paths(context["claims"], load_run(context["repo"]), requirement_id)
        )
    return_to = _safe_review_return(_one(query, "return_to"))
    if return_to:
        model["return_to"] = return_to
    return researcher.requirement_page(model)


def handle_post(root: Path, path: str, form: dict, *, sources: list, trust: dict):
    """Return a redirect URL, or HTML bytes for Create. None if this route is not ours."""
    if path not in {
        "/discover/feedback/vote",
        "/discover/feedback/checks",
        "/discover/feedback/add",
        "/discover/feedback/motivation",
        "/discover/claims/create",
        "/discover/claims/rebind",
    }:
        return None
    context = _context(root, form, sources)
    requirement_id = _one(form, "requirement_id")
    requirement = _requirement(context, requirement_id)
    known = [item["id"] for item in context["requirements"]]
    file_path = _one(form, "path")
    common = dict(
        workspace=root,
        repo_id=context["repo_id"],
        source_id=context["source_id"],
        timestamp=context["timestamp"],
        requirement_id=requirement_id,
        path=file_path,
        known_ids=known,
    )
    if path == "/discover/claims/rebind":
        claim_id = _one(form, "claim_id").strip()
        if not claim_id:
            raise ModelError("claim", "id", "the Claim to rebind")
        claim = read_claim(context["claims_dir"] / f"{claim_id}.json")
        from studio.review.impl.items import (
            _workspace_from_return,
            items_ask_from_form,
            items_file_still_older,
            items_save_declined,
            items_upgrade_ask_html,
            items_write_needs_ask,
            record_rebind,
        )

        items_path = _workspace_from_return(context["repo"], _one(form, "return_to"))
        before_items = items_path.read_bytes() if items_path is not None and items_path.is_file() else b""
        if items_path is not None and items_file_still_older(items_path):
            if items_save_declined(form):
                return _back(context, requirement_id, return_to=_one(form, "return_to"))
            if (form.get("upgrade") or [""])[0].strip() != "1":
                return items_upgrade_ask_html(form, "/discover/claims/rebind")
        asked = _write_claim_asking(
            context["claims_dir"],
            rebind_requirement(claim, requirement),
            form,
            path,
        )
        if asked is not None:
            return asked
        record_rebind(
            context["repo"],
            _one(form, "return_to"),
            claim_id,
            ask=items_ask_from_form(form),
        )
        if items_path is not None and items_write_needs_ask(items_path, before_items, form):
            return items_upgrade_ask_html(form, "/discover/claims/rebind")
        return _back(context, requirement_id, return_to=_one(form, "return_to"))
    if path == "/discover/feedback/vote":
        save_vote(**common, vote=_one(form, "vote"))
        return _back(context, requirement_id, return_to=_one(form, "return_to"))
    if path == "/discover/feedback/checks":
        wrote_claim = False
        try:
            check, args, label = _check_from_form(file_path, form)
            if _one(form, "overlap_confirm") != "1":
                rows = source_overlap(
                    _claim_being_saved(context, requirement_id, file_path, form, check, args),
                    context["claims"],
                )
                if rows:
                    model = _with_signing(context, requirement, form, trust)
                    return_to = _safe_review_return(_one(form, "return_to"))
                    if return_to:
                        model["return_to"] = return_to
                    model["overlap"] = {
                        "rows": rows,
                        "fields": _posted_fields(form),
                        "cancel_href": _back(context, requirement_id, return_to=_one(form, "return_to")),
                    }
                    return researcher.requirement_page(model)
            # A row that already is a Claim names that Claim. The same file can
            # belong to another Claim, so the path alone is not the identity.
            claim_id = _one(form, "claim_id").strip()
            if claim_id:
                wrote_claim = _update_named_claim(
                    context, claim_id, requirement_id, form, check, args, label
                )
            elif _one(form, "edit_index").isdigit() and _claim_for_path(
                context["claims"], requirement_id, file_path
            ) is not None:
                wrote_claim = _update_claim_check(
                    context, requirement_id, file_path, form, check, args, label
                )
            else:
                document = save_check(**common, check=check, args=args, label=label)
                wrote_claim = _sync_claim(context, requirement, file_path, document, form)
            if isinstance(wrote_claim, bytes):
                return wrote_claim
        except (ModelError, CheckError) as exc:
            model = _with_signing(context, requirement, form, trust)
            return_to = _safe_review_return(_one(form, "return_to"))
            if return_to:
                model["return_to"] = return_to
            model["check_error"] = {
                "path": file_path,
                "check": _one(form, "check"),
                "invalid": _invalid_fields(exc),
                "values": {key: _one(form, key) for key in _CHECK_FIELDS},
            }
            return researcher.requirement_page(model)
        if wrote_claim:
            breakout = _review_breakout(form)
            if breakout is not None:
                return breakout
        return _back(context, requirement_id, return_to=_one(form, "return_to"))
    if path == "/discover/feedback/motivation":
        wrote = _choose_motivation(root, context, requirement_id, file_path, form, known)
        if isinstance(wrote, bytes):
            return wrote
        if wrote:
            breakout = _review_breakout(form)
            if breakout is not None:
                return breakout
        return _back(context, requirement_id, return_to=_one(form, "return_to"))
    if path == "/discover/feedback/add":
        add_finding(**common, repo=context["repo"], rationale=_one(form, "rationale"))
        return _back(
            context,
            requirement_id,
            open_checks=file_path,
            return_to=_one(form, "return_to"),
        )
    marks = _marks(context, requirement_id)
    entry = marks.get(file_path) if isinstance(marks.get(file_path), dict) else {}
    checks = [item for item in (entry.get("checks") or []) if isinstance(item, dict)]
    if not checks:
        model = _with_signing(context, requirement, form, trust)
        model["notice"] = "This finding has no checks, so no Claim was created."
        return_to = _safe_review_return(_one(form, "return_to"))
        if return_to:
            model["return_to"] = return_to
        return researcher.requirement_page(model)
    description = _one(form, "description").strip() or str(entry.get("human_why") or "").strip()
    if not description:
        model = _with_signing(context, requirement, form, trust)
        model["notice"] = "A Claim needs a description of why this evidence supports the Requirement."
        return_to = _safe_review_return(_one(form, "return_to"))
        if return_to:
            model["return_to"] = return_to
        return researcher.requirement_page(model)
    try:
        source = _claim_source(requirement, form)
    except ModelError as exc:
        model = _with_signing(context, requirement, form, trust)
        model["notice"] = str(exc)
        return_to = _safe_review_return(_one(form, "return_to"))
        if return_to:
            model["return_to"] = return_to
        return researcher.requirement_page(model)
    outcomes = create_configured_claims(
        context["claims_dir"],
        requirement=requirement,
        known_ids=known,
        source=source,
        args={"path": file_path},
        checks=checks,
        description=description,
    )
    if any(isinstance(item, dict) and item.get("outcome") == "created" for item in outcomes):
        breakout = _review_breakout(form)
        if breakout is not None:
            return breakout
    context["claims"] = read_claims(context["claims_dir"])
    model = _with_signing(context, requirement, form, trust)
    return_to = _safe_review_return(_one(form, "return_to"))
    if return_to:
        model["return_to"] = return_to
    model["outcomes"] = outcomes
    return_to = _safe_review_return(_one(form, "return_to"))
    if return_to:
        model["return_to"] = return_to
    return researcher.requirement_page(model)


def _context(root: Path, bag: dict, sources: list) -> dict:
    repo_id = _one(bag, "repo") or _one(bag, "repo_id")
    pack_id = _one(bag, "pack") or _one(bag, "pack_id")
    timestamp = _one(bag, "timestamp")
    if pack_id and timestamp and timestamp != CURBPACK_COPY:
        return _working_copy_context(root, repo_id, pack_id, timestamp)
    if pack_id:
        return _pack_context(root, repo_id, pack_id)
    source_id = _one(bag, "source") or _one(bag, "source_id")
    timestamp = _one(bag, "timestamp")
    row = find_repo(load_repos(root), repo_id)
    if row is None:
        raise ModelError("discover", "repo_id", f"a registered repository, not {repo_id}")
    source = next((item for item in sources if item.get("source_id") == source_id), None)
    if source is None:
        raise ModelError("discover", "source_id", f"a registered source, not {source_id}")
    pack_id = source.get("pack_id")
    if not isinstance(pack_id, str) or not pack_id:
        raise ModelError("discover", "pack_id", "a pack id on the source")
    resolve_copy_ref(root, pack_id, timestamp)
    repo = resolve_repo_path(root, str(row.get("path") or ""))
    job = latest_job(root / "jobs", repo_id=repo_id, source_id=source_id, timestamp=timestamp)
    feedback = load_feedback(root, repo_id, source_id, timestamp)
    folder = repo_claims_dir(repo)
    from common.jsonio import read_json
    from common.validate import load_curbpack

    config = load_curbpack(repo / "curbpack.json")
    requirements = selected_pack_requirements(repo, pack_id, config)
    claims = read_claims(folder) if folder.is_dir() else []
    return {
        "repo_id": repo_id,
        "repo_name": str(row.get("name") or repo_id),
        "source_id": source_id,
        "section_name": str(source.get("name") or source_id),
        "section_id": str(source.get("section_id") or ""),
        "timestamp": timestamp,
        "repo": repo,
        "claims_dir": folder,
        "requirements": requirements,
        "workspace": root,
        "job": job,
        "feedback": feedback,
        "claims": claims,
    }


def _working_copy_context(root: Path, repo_id: str, pack_id: str, timestamp: str) -> dict:
    """Requirements from the working copy Compare or Take Ownership just saved."""
    row = find_repo(load_repos(root), repo_id)
    if row is None:
        raise ModelError("discover", "repo_id", f"a registered repository, not {repo_id}")
    repo = resolve_repo_path(root, str(row.get("path") or ""))
    directory = select_working_copy(root, pack_id, timestamp)
    _pack, requirements = load_working_copy(directory)
    folder = repo_claims_dir(repo)
    claims = read_claims(folder) if folder.is_dir() else []
    job = latest_job(root / "jobs", repo_id=repo_id, source_id=pack_id, timestamp=timestamp)
    feedback = load_feedback(root, repo_id, pack_id, timestamp)
    return {
        "repo_id": repo_id,
        "repo_name": str(row.get("name") or repo_id),
        "source_id": pack_id,
        "pack_id": pack_id,
        "section_name": pack_id,
        "section_id": "",
        "timestamp": timestamp,
        "repo": repo,
        "workspace": root,
        "claims_dir": folder,
        "requirements": [
            item for item in requirements if isinstance(item, dict) and isinstance(item.get("id"), str)
        ],
        "job": job,
        "feedback": feedback,
        "claims": claims,
    }


def _pack_context(root: Path, repo_id: str, pack_id: str) -> dict:
    """Requirements and claims for one pack named in the repo's curbpack.json."""
    row = find_repo(load_repos(root), repo_id)
    if row is None:
        raise ModelError("discover", "repo_id", f"a registered repository, not {repo_id}")
    repo = resolve_repo_path(root, str(row.get("path") or ""))
    from common.jsonio import read_json
    from common.validate import load_curbpack

    config_path = repo / "curbpack.json"
    if not config_path.is_file():
        raise ModelError("curbpack.json", "packs", "a curbpack.json in the chosen repository")
    config = load_curbpack(config_path)
    if pack_id not in config["packs"]:
        raise ModelError("discover", "pack_id", f"a pack named in curbpack.json, not {pack_id}")
    folder = repo_claims_dir(repo)
    requirements = selected_pack_requirements(repo, pack_id, config)
    claims = read_claims(folder) if folder.is_dir() else []
    job = latest_job(root / "jobs", repo_id=repo_id, source_id=pack_id, timestamp=CURBPACK_COPY)
    feedback = load_feedback(root, repo_id, pack_id, CURBPACK_COPY)
    return {
        "repo_id": repo_id,
        "repo_name": str(row.get("name") or repo_id),
        "source_id": pack_id,
        "pack_id": pack_id,
        "section_name": pack_display_name(repo, pack_id),
        "section_id": "",
        "timestamp": CURBPACK_COPY,
        "repo": repo,
        "workspace": root,
        "claims_dir": folder,
        "requirements": requirements,
        "job": job,
        "feedback": feedback,
        "claims": claims,
    }


def _requirement(context: dict, requirement_id: str) -> dict:
    for item in context["requirements"]:
        if item.get("id") == requirement_id:
            return item
    raise ModelError("discover", "requirement_id", f"an id in this pack, not {requirement_id}")


def _with_signing(context: dict, requirement: dict, bag: dict, trust: dict) -> dict:
    model = _requirement_model(context, requirement, bag)
    model["signing"] = signing_label(
        context["claims"],
        requirement["id"],
        context["repo"],
        trust,
        claims_dir=context["claims_dir"],
    )
    return model


def _requirement_model(context: dict, requirement: dict, bag: dict) -> dict:
    requirement_id = requirement["id"]
    block = None
    if isinstance(context.get("job"), dict):
        for row in context["job"].get("results") or []:
            if isinstance(row, dict) and row.get("requirement_id") == requirement_id:
                block = row
                break
    if block is None:
        from discovery.try_run import load_try_result

        workspace = context.get("workspace")
        if isinstance(workspace, Path):
            tried = load_try_result(workspace / "jobs", requirement_id, str(context.get("repo_id") or ""))
            if isinstance(tried, dict):
                block = {
                    "requirement_id": requirement_id,
                    "candidates": list(tried.get("candidates") or []),
                }
    return {
        **_ids(context),
        "requirement": requirement,
        "candidates": (block or {}).get("candidates") or [],
        "marks": _marks(context, requirement_id),
        "claims": context["claims"],
        "model": (context.get("job") or {}).get("model") or "",
        "notice": _one(bag, "notice"),
        "open_checks": _one(bag, "open_checks"),
        "repo_files": _repo_files(context["repo"]),
        "researcher_mode": researcher_mode(context["repo"]),
    }


def _marks(context: dict, requirement_id: str) -> dict:
    requirements = context["feedback"].get("requirements") or {}
    marks = requirements.get(requirement_id)
    return marks if isinstance(marks, dict) else {}


def _candidate(context: dict, requirement_id: str, path: str) -> dict | None:
    model = _requirement_model(context, _requirement(context, requirement_id), {})
    for item in model["candidates"]:
        if isinstance(item, dict) and item.get("path") == path:
            return item
    return None


def _ids(context: dict) -> dict:
    return {
        "repo_id": context["repo_id"],
        "repo_name": context.get("repo_name") or context["repo_id"],
        "source_id": context["source_id"],
        "section_name": context.get("section_name") or context["source_id"],
        "section_id": context.get("section_id") or "",
        "timestamp": context["timestamp"],
        "pack_id": context.get("pack_id") or "",
    }


def _split(path: str) -> tuple[str, str]:
    rest = path[len("/discover/claims/") :]
    if rest.endswith("/file"):
        return rest[: -len("/file")], "file"
    return rest, "page"


def _back(context: dict, requirement_id: str, **extra: str) -> str:
    from urllib.parse import quote

    pack_id = str(context.get("pack_id") or "")
    if pack_id:
        query = researcher._pack_query(
            context["repo_id"],
            pack_id,
            str(context.get("timestamp") or ""),
        )
    else:
        repo = quote(context["repo_id"])
        query = (
            f"repo={repo}&source={quote(context['source_id'])}"
            f"&timestamp={quote(context['timestamp'])}"
        )
    for key, value in extra.items():
        if not value:
            continue
        if key == "return_to":
            safe = _safe_review_return(value)
            if not safe:
                continue
            query += f"&return_to={quote(safe, safe='')}"
            continue
        query += f"&{quote(key)}={quote(value)}"
    return f"/discover/claims/{quote(requirement_id)}?{query}"


def _safe_review_return(raw: str) -> str:
    value = (raw or "").strip()
    if value != "/review" and not value.startswith("/review?"):
        return ""
    if value.startswith("//") or any(ch in value for ch in "\\\n\r<>\"'"):
        return ""
    return value


def _review_breakout(form: dict) -> bytes | None:
    import html
    import json

    raw = _safe_review_return(_one(form, "return_to"))
    if not raw:
        return None
    join = "&" if "?" in raw else "?"
    target = f"{raw}{join}claim_changed=1"
    encoded = json.dumps(target).replace("<", "\\u003c").replace(">", "\\u003e")
    return (
        "<!doctype html><title>Return to Review</title>"
        f"<script>window.top.location.replace({encoded})</script>"
        f"<p><a href=\"{html.escape(target)}\" target=\"_top\">Continue to Review</a></p>"
    ).encode("utf-8")


def _check_from_form(path: str, form: dict) -> tuple[str, dict, str]:
    """Map a PoC picker choice onto a Packs v2 check the runner can execute."""
    choice = _one(form, "check")
    if choice == "exist":
        extra = [part.strip() for part in _one(form, "require_tree_paths").split(",") if part.strip()]
        paths = [path]
        for item in extra:
            if item not in paths:
                paths.append(item)
        return "exist", {"paths": paths}, ""
    if choice == "contents":
        check, args = _file_present(path, form)
        if check == "exist":
            raise ModelError("contents", "probes", "at least one probe; use exist when only presence matters")
        return check, args, ""
    if choice == "file_present":
        check, args = _file_present(path, form)
        return check, args, "file_present"
    if choice == "text_forbid":
        return "contents", {"path": path, "probes": [{"kind": "pattern", "pattern": _one(form, "pattern")}]}, "text_forbid"
    if choice == "anti_placeholder":
        return "contents", {"path": path, "probes": [{"kind": "placeholder"}]}, "anti_placeholder"
    if choice == "contents":
        return _contents_probe(path, form)
    if choice == "dep_ban":
        versions = [part.strip() for part in _one(form, "banned_versions").split(",") if part.strip()]
        return "dep_ban", {"package": _one(form, "package"), "banned_versions": versions}, ""
    if choice == "fresh":
        args: dict = {"path": path}
        if _one(form, "max_age_days"):
            args["max_age_days"] = _integer(form, "max_age_days")
        if _one(form, "since_ref"):
            args["since_ref"] = _one(form, "since_ref")
        return "fresh", args, ""
    if choice == "owned":
        args = {"path": path, "bind_repo_token": _one(form, "owned_bind_repo_token") in {"1", "true", "on"}}
        if _one(form, "require_git_author_name"):
            args["name"] = _one(form, "require_git_author_name")
        if _one(form, "require_git_author_email"):
            args["email"] = _one(form, "require_git_author_email")
        return "owned", args, ""
    raise ModelError(
        "discover",
        "check",
        "file_present, text_forbid, anti_placeholder, dep_ban, fresh, or owned",
    )


def _file_present(path: str, form: dict) -> tuple[str, dict]:
    probes = []
    if _one(form, "min_bytes"):
        probes.append({"kind": "size", "bytes": _integer(form, "min_bytes"), "op": ">="})
    if _one(form, "min_words"):
        probes.append({"kind": "words", "n": _integer(form, "min_words"), "op": ">="})
    headers = [part.strip() for part in _one(form, "require_headers").split(",") if part.strip()]
    if headers:
        probes.append({"kind": "headers", "headers": headers})
    if _one(form, "fp_bind_repo_token") in {"1", "true", "on"}:
        probes.append({"kind": "token"})
    extra = [part.strip() for part in _one(form, "require_tree_paths").split(",") if part.strip()]
    paths = [path, *extra]
    if not probes:
        return "exist", {"paths": paths}
    if len(paths) == 1:
        return "contents", {"path": path, "probes": probes}
    return "contents", {"paths": paths, "probes": probes}


def _contents_probe(path: str, form: dict) -> tuple[str, dict, str]:
    kind = _one(form, "probe_kind") or "pattern"
    probe: dict = {"kind": kind}
    if kind == "pattern":
        probe["pattern"] = _one(form, "pattern")
    elif kind == "size":
        probe["bytes"] = _integer(form, "bytes")
        probe["op"] = _one(form, "op") or ">="
    elif kind == "words":
        probe["n"] = _integer(form, "n")
        probe["op"] = _one(form, "op") or ">="
    elif kind == "headers":
        headers = [part.strip() for part in _one(form, "headers").split(",") if part.strip()]
        probe["headers"] = headers
    elif kind not in {"token", "placeholder"}:
        raise ModelError("contents", "kind", "size, words, headers, token, pattern, or placeholder")
    return "contents", {"path": path, "probes": [probe]}, ""


def _integer(form: dict, key: str) -> int:
    raw = _one(form, key)
    if not raw.lstrip("-").isdigit():
        raise ModelError("contents", key, "integer")
    return int(raw)


def _choose_motivation(
    root: Path, context: dict, requirement_id: str, file_path: str, form: dict, known_ids: list
) -> bool:
    """Keep drops the green sentence. Take copies it into description."""
    why = _one(form, "why").strip()
    choice = _one(form, "choice")
    if choice == "keep":
        dismiss_why(
            root,
            repo_id=context["repo_id"],
            source_id=context["source_id"],
            timestamp=context["timestamp"],
            requirement_id=requirement_id,
            path=file_path,
            why=why,
            known_ids=known_ids,
        )
        return False
    if choice != "take" or not why:
        return False
    claim = _claim_for_path(context["claims"], requirement_id, file_path)
    if not isinstance(claim, dict):
        return False
    if str(claim.get("description") or "").strip() == why:
        return False
    if isinstance(claim.get("signed"), dict) and _one(form, "unsign") != "1":
        return False
    asked = _write_claim_asking(
        context["claims_dir"],
        rebind(claim, description=why),
        form,
        "/discover/feedback/motivation",
    )
    if asked is not None:
        return asked
    return True


def _claim_being_saved(
    context: dict,
    requirement_id: str,
    file_path: str,
    form: dict,
    check: str,
    args: dict,
) -> dict:
    """The Claim this save would write, including the check, before it is stored."""
    existing = None
    claim_id = _one(form, "claim_id").strip()
    if claim_id:
        file = context["claims_dir"] / f"{claim_id}.json"
        if file.is_file():
            loaded = read_claim(file)
            if loaded.get("requirement_id") == requirement_id and str(loaded.get("id") or "") == claim_id:
                existing = loaded
    if existing is None and _one(form, "edit_index").isdigit():
        existing = _claim_for_path(context["claims"], requirement_id, file_path)
    checks = [item for item in (existing or {}).get("checks") or [] if isinstance(item, dict)]
    proposed = {"check": check, "args": args}
    raw = _one(form, "edit_index")
    if raw.isdigit() and 0 <= int(raw) < len(checks):
        checks = [*checks]
        checks[int(raw)] = proposed
    else:
        checks = [*checks, proposed]
    stored = (existing or {}).get("args")
    if not isinstance(stored, dict):
        stored = {"path": file_path}
    return {
        "id": str((existing or {}).get("id") or ""),
        "requirement_id": requirement_id,
        "args": stored,
        "checks": checks,
    }


def _posted_fields(form: dict) -> list[dict]:
    fields = []
    for key, value in form.items():
        if key == "overlap_confirm":
            continue
        text = value[0] if isinstance(value, list) else value
        fields.append({"name": str(key), "value": "" if text is None else str(text)})
    return fields


def _update_named_claim(
    context: dict,
    claim_id: str,
    requirement_id: str,
    form: dict,
    check: str,
    args: dict,
    label: str,
) -> bool:
    """Append or replace one check on the Claim the row named."""
    folder = context["claims_dir"]
    file = folder / f"{claim_id}.json"
    if not file.is_file():
        raise ModelError("claim", "id", "a saved claim")
    claim = read_claim(file)
    if claim.get("requirement_id") != requirement_id or str(claim.get("id") or "") != claim_id:
        raise ModelError("claim", "id", "a claim for this requirement")
    return _store_check(context, claim, form, check, args, label)


def _update_claim_check(
    context: dict,
    requirement_id: str,
    file_path: str,
    form: dict,
    check: str,
    args: dict,
    label: str,
) -> bool:
    """Replace one saved check, or append one. Other checks on the claim stay."""
    claim = _claim_for_path(context["claims"], requirement_id, file_path)
    if claim is None:
        return False
    return _store_check(context, claim, form, check, args, label)


def _store_check(
    context: dict,
    claim: dict,
    form: dict,
    check: str,
    args: dict,
    label: str,
) -> bool | bytes:
    proposed = {"check": check, "args": args}
    if label:
        proposed["label"] = label
    checks = [item for item in claim.get("checks") or [] if isinstance(item, dict)]
    raw = _one(form, "edit_index")
    previous = None
    if raw.isdigit():
        index = int(raw)
        if not 0 <= index < len(checks):
            raise ModelError("claim", "checks", "a check on this claim")
        previous = checks[index]
        checks[index] = proposed
    elif not any(item.get("check") == check and item.get("args") == args for item in checks):
        checks.append(proposed)
    if checks == [item for item in claim.get("checks") or [] if isinstance(item, dict)]:
        return False
    if isinstance(claim.get("signed"), dict) and _one(form, "unsign") != "1":
        raise ModelError("claim", "signed", "confirmation before changing a signed claim")
    return_to = _one(form, "return_to")
    from studio.review.impl.items import _workspace_from_return, remember_studio_edit

    workspace = _workspace_from_return(context["repo"], return_to)
    if workspace is not None:
        claim_file = context["claims_dir"] / f"{claim.get('id')}.json"
        from studio.review.impl.items import items_ask_from_form, items_upgrade_ask_html, items_write_needs_ask

        before_items = workspace.read_bytes() if workspace.is_file() else b""
        remember_studio_edit(
            workspace,
            claim,
            str(claim_file.resolve().relative_to(Path(context["repo"]).resolve())),
            {"claim_id": str(claim.get("id") or ""), "check": check},
            ask=items_ask_from_form(form),
        )
        if items_write_needs_ask(workspace, before_items, form):
            return items_upgrade_ask_html(form, "/discover/feedback/checks")
    asked = _write_claim_asking(
        context["claims_dir"],
        rebind(claim, checks=checks),
        form,
        "/discover/feedback/checks",
    )
    if asked is not None:
        return asked
    if isinstance(previous, dict):
        from studio.review.impl.items import record_check_change

        from studio.review.impl.items import (
            _workspace_from_return,
            items_ask_from_form,
            items_upgrade_ask_html,
            items_write_needs_ask,
        )

        items_path = _workspace_from_return(context["repo"], _one(form, "return_to"))
        before_items = items_path.read_bytes() if items_path is not None and items_path.is_file() else b""
        record_check_change(
            context["repo"],
            _one(form, "return_to"),
            str(claim.get("id") or ""),
            str(previous.get("check") or ""),
            previous.get("args") if isinstance(previous.get("args"), dict) else {},
            check,
            args,
            name=_one(form, "name"),
            ask=items_ask_from_form(form),
        )
        if items_path is not None and items_write_needs_ask(items_path, before_items, form):
            return items_upgrade_ask_html(form, "/discover/feedback/checks")
    if workspace is not None:
        from urllib.parse import parse_qs, urlparse

        from studio.check.check_model import regress_remediation

        query = parse_qs(urlparse(return_to).query)
        source = (query.get("report") or query.get("result") or [""])[0]
        if source:
            from studio.review.impl.items import items_ask_from_form, items_home, items_upgrade_ask_html, items_write_needs_ask

            items_path = items_home(context["repo"], Path(source))
            before_items = items_path.read_bytes() if items_path.is_file() else b""
            regress_remediation(context["repo"], source, ask=items_ask_from_form(form))
            if items_write_needs_ask(items_path, before_items, form):
                return items_upgrade_ask_html(form, "/discover/feedback/checks")
    return True


def _claim_for_path(claims: list, requirement_id: str, path: str) -> dict | None:
    wanted = path.strip()
    for claim in claims:
        if not isinstance(claim, dict) or claim.get("requirement_id") != requirement_id:
            continue
        args = claim.get("args") if isinstance(claim.get("args"), dict) else {}
        if str(args.get("path") or "").strip() == wanted:
            return claim
    return None


def _sync_claim(context: dict, requirement: dict, file_path: str, feedback: dict, form: dict) -> bool:
    """A row with one or more checks is the Claim. Saving a check writes that file."""
    requirement_id = requirement["id"]
    marks = (feedback.get("requirements") or {}).get(requirement_id) or {}
    entry = marks.get(file_path) if isinstance(marks.get(file_path), dict) else {}
    checks = [
        {"check": item["check"], "args": item["args"]}
        for item in (entry.get("checks") or [])
        if isinstance(item, dict) and item.get("check") and isinstance(item.get("args"), dict)
    ]
    if not checks:
        return False
    description = str(entry.get("human_why") or "").strip() or _candidate_why(context, requirement_id, file_path)
    if not description:
        raise ModelError(
            "claim",
            "description",
            "a rationale for why this evidence source supports the Requirement",
        )
    source = _claim_source(requirement, form)
    known = [item["id"] for item in context["requirements"]]
    claim_id = suggest_claim_id(requirement_id, file_path)
    directory = context["claims_dir"]
    destination = directory / f"{claim_id}.json"
    if destination.is_file():
        existing = read_claim(destination)
        same = (
            existing.get("source") == source
            and existing.get("args") == {"path": file_path}
            and existing.get("checks") == checks
            and existing.get("description") == description
        )
        if same:
            return False
        asked = _write_claim_asking(
            directory,
            rebind(
                existing,
                source=source,
                args={"path": file_path},
                checks=checks,
                description=description,
            ),
            form,
            "/discover/feedback/checks",
        )
        if asked is not None:
            return asked
        return True
    create_configured_claims(
        directory,
        requirement=requirement,
        known_ids=known,
        source=source,
        args={"path": file_path},
        checks=checks,
        description=description,
        claim_id=claim_id,
    )
    return True


def _candidate_why(context: dict, requirement_id: str, file_path: str) -> str:
    job = context.get("job")
    if not isinstance(job, dict):
        return ""
    for block in job.get("results") or []:
        if not isinstance(block, dict) or block.get("requirement_id") != requirement_id:
            continue
        rows = list(block.get("candidates") or []) + list(block.get("dismissed") or [])
        for row in rows:
            if isinstance(row, dict) and row.get("path") == file_path:
                return str(row.get("why") or "").strip()
    return ""


def _claim_source(requirement: dict, form: dict) -> str:
    posted = _one(form, "claim_source").strip()
    if posted:
        return posted
    ids = _source_ids(requirement)
    if len(ids) == 1:
        return ids[0]
    raise ModelError("claim", "source", "one source id from discovery_hints.sources")


def _source_ids(requirement: dict) -> list[str]:
    hints = requirement.get("discovery_hints") if isinstance(requirement.get("discovery_hints"), dict) else {}
    sources = hints.get("sources") if isinstance(hints, dict) else None
    ids = []
    for item in sources or []:
        if isinstance(item, dict) and isinstance(item.get("source"), str) and item["source"] not in ids:
            ids.append(item["source"])
    return ids


_CHECK_FIELDS = (
    "min_bytes",
    "min_words",
    "require_headers",
    "fp_bind_repo_token",
    "require_tree_paths",
    "pattern",
    "package",
    "banned_versions",
    "max_age_days",
    "since_ref",
    "owned_bind_repo_token",
    "require_git_author_email",
    "require_git_author_name",
)


def _write_claim_asking(directory: Path, claim: dict, form: dict, action: str):
    from studio.claim.claims_model import (
        _claim_ask_from_form,
        claim_upgrade_ask_html,
        claim_write_needs_ask,
    )

    path = directory / f"{claim['id']}.json"
    before = path.read_bytes() if path.is_file() else b""
    write_claim(directory, claim, ask=_claim_ask_from_form(form))
    if claim_write_needs_ask(path, before, form):
        return claim_upgrade_ask_html(form, action)
    return None


def _invalid_fields(exc: BaseException) -> list[str]:
    field = getattr(exc, "field", "")
    if field in {"min_bytes", "bytes"}:
        return ["min_bytes"]
    if field in {"min_words", "n"}:
        return ["min_words"]
    if field == "max_age_days":
        return ["max_age_days"]
    if field == "pattern":
        return ["pattern"]
    if field == "package":
        return ["package"]
    if field == "probes":
        return ["min_bytes", "min_words", "require_headers"]
    return []


def _repo_files(repo: Path, *, limit: int = 500) -> list[str]:
    """Repo-relative files a person can pick when adding a candidate by hand."""
    root = repo.resolve()
    if not root.is_dir():
        return []
    paths = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        try:
            relative = path.relative_to(root).as_posix()
        except ValueError:
            continue
        if relative.startswith("."):
            continue
        paths.append(relative)
        if len(paths) >= limit:
            break
    return paths


def _one(bag: dict, key: str) -> str:
    value = bag.get(key) or [""]
    if isinstance(value, list):
        return str(value[0] if value else "").strip()
    return str(value).strip()
