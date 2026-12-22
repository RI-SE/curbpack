"""CurbpackStudioConfig: the user studio file and the product override file.

The user file is a versioned Document. The product file stays an override
document and cannot set format_version. The two documents stay separate.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Optional

from common.errors import ModelError
from common.jsonio import read_json
from common.store import CURRENT_FORMAT_VERSION, PRODUCTION_FORMAT_STEPS

from .base import Document


class UserStudioFile(Document):
    """The user file ~/.curbpack/curbpack-studio.json."""

    format_steps: ClassVar[tuple] = PRODUCTION_FORMAT_STEPS

    bind: dict
    model: dict
    prompts: dict
    paths: dict
    researcher_mode: bool = False
    format_version: Optional[int] = None
    installation: Optional[dict] = None
    releases: Optional[dict] = None

    @classmethod
    def _object_name(cls) -> str:
        return "curbpack-studio.json"

    @classmethod
    def from_file(cls, path: Path, *, sealed: bool = False) -> "UserStudioFile":
        path = Path(path)
        text = cls._read_document_text(path)
        document = cls.from_json(text, sealed=sealed, source=path)
        document._set_private("_load_path", path)
        return document

    @classmethod
    def _shape(cls, raw: object, *, sealed: bool) -> dict:
        from discovery.studio import validate_user_studio_config

        return validate_user_studio_config(raw)


class CurbpackStudioConfig:
    """Loads both studio files. A reader returns the value that applies."""

    def __init__(
        self,
        *,
        user: Optional[UserStudioFile],
        project: dict,
        user_read_version: Optional[int],
        repo: Optional[Path],
        home: Optional[Path],
    ) -> None:
        self.user = user
        self.project = project
        self.user_read_version = user_read_version
        self.repo = repo
        self.home = home

    @classmethod
    def load(
        cls,
        repo: Path | None = None,
        home: Path | None = None,
        *,
        include_user: bool = True,
    ) -> "CurbpackStudioConfig":
        from discovery.studio import studio_file, user_studio_file, validate_project_studio

        user = None
        user_read_version = None
        if include_user:
            user_path = user_studio_file(home)
            if user_path.is_file():
                user = UserStudioFile.from_file(user_path)
                user_read_version = 0 if user.upgraded else CURRENT_FORMAT_VERSION
        project: dict = {}
        if repo is not None:
            project_path = studio_file(repo)
            if project_path.is_file():
                project = validate_project_studio(read_json(project_path))
        return cls(
            user=user,
            project=project,
            user_read_version=user_read_version,
            repo=Path(repo) if repo is not None else None,
            home=home,
        )

    def value(self, block: str, key: str):
        from discovery.studio import created_studio_config

        current = self.project.get(block)
        if isinstance(current, dict) and key in current:
            return current[key]
        if self.user is not None:
            held = getattr(self.user, block)
            if isinstance(held, dict) and key in held:
                return held[key]
        return created_studio_config()[block][key]

    def save_user(self, document: dict, *, do_upgrade: bool = True) -> UserStudioFile:
        from discovery.studio import user_studio_file, validate_user_studio_config

        path = user_studio_file(self.home)
        incoming = dict(document)
        if path.is_file():
            existing = self.user.model_dump() if self.user is not None else UserStudioFile.from_file(path).model_dump()
            if "installation" not in incoming and "installation" in existing:
                incoming["installation"] = existing["installation"]
            if "releases" not in incoming and "releases" in existing:
                incoming["releases"] = existing["releases"]
        incoming["format_version"] = CURRENT_FORMAT_VERSION
        written = validate_user_studio_config(incoming)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.is_file():
            model = self.user if self.user is not None else UserStudioFile.from_file(path)
            model.apply_mapping(written)
            # REL-03: a Studio save writes the current format even when the
            # settings themselves did not change. Document.save writes only
            # a dirty object, so the save marks that object dirty first.
            model._set_private("_dirty", True)
            model.save(do_upgrade=do_upgrade)
            self.user = model
            return model
        model = UserStudioFile.model_validate(UserStudioFile._shape(written, sealed=False))
        model._set_private("_dirty", True)
        model._set_private("_upgraded", False)
        model.save(path)
        self.user = model
        return model

    def save_project(self, document: dict) -> dict:
        from discovery.studio import studio_file, validate_project_studio

        if self.repo is None:
            raise ModelError("curbpack-studio.json", "repo", "a chosen repository")
        written = validate_project_studio(document)
        from common.jsonio import write_json

        write_json(studio_file(self.repo), written)
        self.project = written
        return written
