"""Readable checks for the Current Project dialog. CHK-01 acceptance tests share these."""

from __future__ import annotations

import re
from html.parser import HTMLParser

DIRECTORIES = ("packs_dir", "claims_dir", "results_dir", "reports_dir")


def config_all_markup(page: str) -> str:
    start = page.find('<dialog id="config-all"')
    if start < 0:
        raise AssertionError("page has no Current Project dialog")
    end = page.find("</dialog>", start)
    if end < 0:
        raise AssertionError("Current Project dialog is not closed")
    return page[start : end + len("</dialog>")]


def config_all_script(page: str) -> str:
    start = page.find('<dialog id="config-all"')
    script = page.find("<script>", start)
    if script < 0:
        raise AssertionError("Current Project dialog has no script")
    end = page.find("</script>", script)
    return page[script:end]


def directory_input(dialog: str, name: str) -> str:
    match = re.search(rf'<input\b[^>]*\bname="{name}"[^>]*>', dialog)
    return match.group(0) if match else ""


def save_button(dialog: str) -> str:
    match = re.search(r"<button\b[^>]*>\s*Save\s*</button>", dialog)
    return match.group(0) if match else ""


def button_has_hidden(tag: str) -> bool:
    return re.search(r"(?:^|\s)hidden(?:\s|=|>|/)", tag) is not None


class _DialogForms(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.forms: list[dict] = []
        self._form: dict | None = None
        self._button: dict | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "form":
            self._form = {"attrs": values, "inputs": [], "buttons": []}
            self.forms.append(self._form)
        elif tag == "input" and self._form is not None:
            self._form["inputs"].append(values)
        elif tag == "button" and self._form is not None:
            self._button = {"attrs": values, "text": ""}
            self._form["buttons"].append(self._button)

    def handle_data(self, data: str) -> None:
        if self._button is not None:
            self._button["text"] += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "button":
            self._button = None
        elif tag == "form":
            self._form = None


def project_directory_form(dialog: str) -> dict:
    """The one form inside the dialog that posts the four directories to /project."""
    parser = _DialogForms()
    parser.feed(dialog)
    matches = [
        form
        for form in parser.forms
        if (form["attrs"].get("action") == "/project" and (form["attrs"].get("method") or "").lower() == "post")
    ]
    if len(matches) != 1:
        raise AssertionError(f"Current Project dialog should contain one POST /project form, found {len(matches)}")
    form = matches[0]
    names = [item.get("name") for item in form["inputs"]]
    for name in (*DIRECTORIES, "repo_id", "action"):
        if names.count(name) != 1:
            raise AssertionError(f"POST /project form should contain {name} once, found {names.count(name)}")
    saves = [
        button
        for button in form["buttons"]
        if button["text"].strip() == "Save" and button["attrs"].get("type") == "submit"
    ]
    if len(saves) != 1:
        raise AssertionError("Save submit is not inside the POST /project form")
    form["save"] = saves[0]
    return form


def form_values(form: dict) -> dict[str, str]:
    return {str(item["name"]): str(item.get("value") or "") for item in form["inputs"] if item.get("name")}
