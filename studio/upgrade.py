"""Upgrade question owned by the caller. Document.save does not ask."""

from __future__ import annotations

session_accept_upgrade = False


def _default_dialog(document) -> tuple[bool, bool]:
    """No answer means this save does not upgrade."""
    return False, False


show_upgrade_dialog = _default_dialog


def reset_upgrade_session() -> None:
    """A later Studio start asks again."""
    global session_accept_upgrade
    session_accept_upgrade = False


def confirm_upgrade(document) -> bool:
    """Ask once the object is dirty and upgraded. A no applies to this save only."""
    global session_accept_upgrade
    if session_accept_upgrade:
        return True
    accepted, remember = show_upgrade_dialog(document)
    if accepted and remember:
        session_accept_upgrade = True
    return bool(accepted)


def revert_upgrade(document) -> None:
    """Reload from the load path. Without a path the in-memory object stays."""
    load_path = getattr(document, "load_path", None)
    if load_path is None:
        return
    restored = type(document).from_file(load_path)
    document._restore(restored)


def form_upgrade_answer(form: dict | None) -> str:
    """Return ask, yes, no, or revert from the existing Studio upgrade form."""
    form = form or {}
    revert = (form.get("revert") or [""])[0].strip() == "1"
    answer = (form.get("upgrade") or [""])[0].strip()
    if revert:
        return "revert"
    if answer == "1":
        return "yes"
    if answer == "0":
        return "no"
    return "ask"


def form_remember_upgrade(form: dict | None) -> bool:
    form = form or {}
    return (form.get("stop_asking") or [""])[0].strip() == "1"


def confirm_upgrade_from_form(form: dict | None) -> bool:
    """HTTP answer for this save. Unanswered does not write."""
    global session_accept_upgrade
    if session_accept_upgrade:
        return True
    decision = form_upgrade_answer(form)
    if decision == "yes":
        if form_remember_upgrade(form):
            session_accept_upgrade = True
        return True
    return False


def still_needs_upgrade(document) -> bool:
    """True when the object is still a dirty upgraded save that was not written."""
    return bool(getattr(document, "dirty", False) and getattr(document, "upgraded", False))


def upgrade_blocked(document, form: dict | None) -> str:
    """Return ask, declined, or empty when the save wrote or did not need an upgrade."""
    if not still_needs_upgrade(document):
        return ""
    if form_upgrade_answer(form) == "ask" and not session_accept_upgrade:
        return "ask"
    return "declined"


def save_confirmed(document, path=None, form: dict | None = None):
    """Ask when needed, then save. Returns the same document."""
    if document.dirty:
        allowed = (not document.upgraded) or (
            confirm_upgrade_from_form(form)
            if form is not None
            else confirm_upgrade(document)
        )
        if allowed:
            document.save(path, do_upgrade=True)
        elif form is not None and form_upgrade_answer(form) == "revert":
            revert_upgrade(document)
    return document
