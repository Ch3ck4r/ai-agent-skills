"""Validate the distributable skill tree. Requires Python 3.10+ and PyYAML."""
from __future__ import annotations

import hashlib
import os
import re
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FIELDS = {"name", "description", "license", "metadata", "compatibility", "allowed-tools"}
MIT_TEXT_SHA256 = "b3989735afc1b6a9d97f2cebe7f7e403568286a0eeb10c4544c5063f4578025b"


class UniqueKeys(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        names = [key.value for key, _ in node.value]
        if len(names) != len(set(names)):
            raise ValueError("duplicate YAML mapping key")
        return super().construct_mapping(node, deep=deep)


def normalized(text: str) -> str:
    return unicodedata.normalize("NFKC", text).casefold()


def private_terms() -> tuple[str, ...]:
    filename = os.environ.get("SKILLS_PRIVATE_TERMS_FILE")
    if not filename:
        return ()
    path = Path(filename).resolve()
    if path.is_relative_to(ROOT):
        raise ValueError("store the private exclusion file outside the repository")
    return tuple(normalized(line.strip()) for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip())


def validate_skill(skill: Path, license_text: str) -> None:
    doc = (skill / "SKILL.md").read_text(encoding="utf-8-sig")
    front = re.match(r"\A---\n(.+?)\n---(?:\n|\Z)", doc, re.S)
    if not front:
        raise ValueError("missing YAML frontmatter")
    data = yaml.load(front[1], Loader=UniqueKeys)
    if not isinstance(data, dict) or set(data) - FIELDS:
        raise ValueError("unknown or invalid frontmatter fields")
    name = data.get("name")
    if name != skill.name or len(skill.name) > 64 or not NAME.fullmatch(skill.name):
        raise ValueError("invalid name or folder mismatch")
    description = data.get("description")
    if not isinstance(description,str) or not description.strip() or len(description) > 1024:
        raise ValueError("description must contain 1 to 1024 characters")
    if data.get("license") != "MIT" or (skill / "LICENSE").read_text(encoding="utf-8") != license_text:
        raise ValueError("skill license or MIT frontmatter does not match the repository")
    if "metadata" in data and (not isinstance(data["metadata"], dict) or
            not all(isinstance(k, str) and isinstance(v, str) for k,v in data["metadata"].items())):
        raise ValueError("metadata must map strings to strings")
    if "compatibility" in data and (not isinstance(data["compatibility"],str) or not 1 <= len(data["compatibility"]) <= 500):
        raise ValueError("invalid compatibility field")


def main() -> int:
    errors = []
    try:
        excluded = private_terms()
    except (OSError, UnicodeError, ValueError):
        print("could not load the external exclusion list", file=sys.stderr)
        return 1
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    if hashlib.sha256((license_text.strip() + "\n").encode()).hexdigest() != MIT_TEXT_SHA256:
        errors.append("LICENSE must contain the agreed MIT license and copyright notice")
    categories = ("Academic/Academic Studying", "Academic/Academic Writing", "Projects", "Writing", "Presentations")
    skills_root = ROOT / "skills"
    skills = []
    for category in categories:
        folder = skills_root / category
        if not folder.is_dir():
            errors.append(f"missing category: {category}")
            continue
        skills.extend(p for p in sorted(folder.iterdir()) if p.is_dir())
    misplaced = {p.parent for p in skills_root.rglob("SKILL.md")} - set(skills)
    if misplaced:
        errors.append("skill located outside the catalog categories")
    if len({s.name for s in skills}) != len(skills):
        errors.append("duplicate skill identifier")
    if not skills:
        errors.append("no skill directories found")
    for skill in skills:
        try:
            validate_skill(skill, license_text)
            if not (skill / "README.md").is_file():
                raise ValueError("missing skill README")
            ui = yaml.load((skill / "agents" / "openai.yaml").read_text(encoding="utf-8"), Loader=UniqueKeys)
            if not isinstance(ui, dict) or not (ui.get("interface") or {}).get("display_name"):
                raise ValueError("missing display name")
        except (OSError, UnicodeError, yaml.YAMLError, ValueError) as exc:
            errors.append(f"{skill.name}: {exc}")
    for path in ROOT.rglob("*"):
        rel = path.relative_to(ROOT)
        if ".git" in rel.parts:
            continue
        if path.is_symlink() or "__pycache__" in rel.parts or path.suffix.casefold() in {".pyc", ".pyo"}:
            errors.append(f"unexpected link or bytecode: {rel}")
            continue
        if any(p in {"Archiv", "_pruefung", "_sicherung"} or "_Claude_" in p or "_Codex_" in p
               or p.startswith(("KONTEXT_UND_UEBERGABE", "AUSWAHL_", "Skill-Pruefbericht")) for p in rel.parts):
            errors.append(f"project administration file: {rel}")
        if any(term in normalized(rel.as_posix()) for term in excluded):
            errors.append("excluded personal name in a path")
        if path.is_file():
            try:
                body = path.read_text(encoding="utf-8-sig")
            except (UnicodeError, OSError):
                errors.append(f"file needs manual inspection: {rel}")
            else:
                if any(term in normalized(body) for term in excluded):
                    errors.append(f"excluded personal name in {rel}")
    for error in errors:
        print(error, file=sys.stderr)
    print(f"{len(skills)} skills checked, {len(errors)} errors")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
