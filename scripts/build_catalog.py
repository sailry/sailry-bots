#!/usr/bin/env python3
"""Validate official Sailry Bot packages and build dist/catalog.json."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from typing import Any

SCHEMA_VERSION = 1
DEFAULT_REPOSITORY = "https://github.com/sailry/sailry-bots"

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}$")
TAG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,31}$")
SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)

MAX_PROMPT_BYTES = 32 * 1024
MAX_SKILL_BYTES = 64 * 1024
MAX_RESOURCE_BYTES = 64 * 1024
MAX_MANIFEST_BYTES = 64 * 1024

REQUIRED_LOCALES = ("zh-CN", "en")

ALLOWED_CATEGORIES = frozenset(
    {
        "development",
        "review",
        "design",
        "research",
        "automation",
        "general",
    }
)

OFFICIAL_AVATARS = frozenset(
    {
        "ow-fox-orange",
        "ow-cat-siamese",
        "ow-dog-shiba",
        "ow-bear-panda",
        "ow-rabbit-lop",
        "ow-owl-barn",
        "ow-pig-pink",
        "ow-penguin-emperor",
        "ow-otter-river",
        "ow-deer-fawn",
        "ow-tiger-bengal",
        "ow-parrot-macaw",
        "ow-chick-yellow",
        "ow-cow-dairy",
        "ow-capybara-sandy",
        "ow-alpaca-cream",
        "ow-hamster-sapphire",
        "ow-cat-tabby",
        "ow-dog-husky",
        "ow-bear-polar",
        "ow-seal-harbor",
        "ow-sheep-blackface",
        "ow-lion-golden",
        "ow-duck-mallard",
        "ow-hedgehog-cinnamon",
        "ow-squirrel-red",
        "ow-monkey-capuchin",
        "ow-beaver-american",
        "ow-chinchilla-gray",
        "ow-ferret-sable",
        "ow-rabbit-dutch",
        "ow-fox-arctic",
        "ow-bear-red-panda",
    }
)

DISALLOWED_SKILL_EXTENSIONS = frozenset(
    {
        ".sh",
        ".bash",
        ".zsh",
        ".ksh",
        ".py",
        ".pyw",
        ".pyc",
        ".exe",
        ".bat",
        ".cmd",
        ".ps1",
        ".psm1",
        ".psd1",
        ".com",
        ".msi",
        ".dll",
        ".so",
        ".dylib",
        ".vbs",
        ".js",
        ".mjs",
        ".cjs",
        ".ts",
        ".rb",
        ".pl",
        ".php",
        ".scr",
        ".jar",
        ".class",
        ".wasm",
        ".bin",
    }
)

ALLOWED_MANIFEST_KEYS = frozenset(
    {"id", "version", "category", "avatar", "read_only", "tags", "locales"}
)
ALLOWED_LOCALE_KEYS = frozenset({"name", "description"})


class CatalogValidationError(ValueError):
    """Raised when a bot package violates catalog validation rules."""


def _reject_symlink(path: Path) -> None:
    if path.is_symlink():
        raise CatalogValidationError(f"Symlink is not allowed: {path}")


def _read_utf8_text_file(path: Path, max_bytes: int, label: str) -> str:
    _reject_symlink(path)
    if not path.is_file():
        raise CatalogValidationError(f"Missing required {label}: {path}")
    raw = path.read_bytes()
    if len(raw) > max_bytes:
        raise CatalogValidationError(
            f"{label} exceeds size limit ({len(raw)} > {max_bytes} bytes): {path}"
        )
    if b"\x00" in raw:
        raise CatalogValidationError(f"Binary content (NUL byte) is not allowed in {label}: {path}")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise CatalogValidationError(f"Invalid UTF-8 in {label} ({path}): {exc}") from exc
    for ch in text:
        code = ord(ch)
        if code < 32 and ch not in ("\t", "\n", "\r"):
            raise CatalogValidationError(
                f"Binary/control byte 0x{code:02x} is not allowed in {label}: {path}"
            )
    return text


def _unquote_yaml_scalar(raw: str) -> str:
    value = raw.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        if value[0] == '"':
            try:
                return json.loads(value)
            except json.JSONDecodeError as exc:
                raise CatalogValidationError(f"Invalid quoted YAML scalar {raw!r}: {exc}") from exc
        return value[1:-1].replace("''", "'")
    return value


def parse_skill_frontmatter(content: str, path: Path) -> tuple[dict[str, str], str]:
    """Parse strict single-line key: value YAML frontmatter from SKILL.md."""
    normalized = content.replace("\r\n", "\n")
    lines = normalized.split("\n")
    if not lines or lines[0].strip() != "---":
        raise CatalogValidationError(f"SKILL.md must begin with YAML frontmatter '---': {path}")

    closing_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            closing_idx = idx
            break
    if closing_idx is None:
        raise CatalogValidationError(f"SKILL.md is missing closing frontmatter '---': {path}")

    meta: dict[str, str] = {}
    for line_no, raw_line in enumerate(lines[1:closing_idx], start=2):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in raw_line:
            raise CatalogValidationError(
                f"Malformed YAML frontmatter line {line_no} in {path}: {raw_line!r}"
            )
        key, value = raw_line.split(":", 1)
        key = key.strip()
        if not key:
            raise CatalogValidationError(f"Empty frontmatter key on line {line_no} in {path}")
        meta[key] = _unquote_yaml_scalar(value)

    body = "\n".join(lines[closing_idx + 1 :]).strip()
    return meta, body


def _validate_manifest(manifest: Any, bot_dir: Path) -> dict[str, Any]:
    if not isinstance(manifest, dict):
        raise CatalogValidationError(f"bot.json must be a JSON object: {bot_dir / 'bot.json'}")

    extra_keys = set(manifest.keys()) - ALLOWED_MANIFEST_KEYS
    if extra_keys:
        raise CatalogValidationError(
            f"Unexpected fields in {bot_dir / 'bot.json'}: {sorted(extra_keys)}"
        )
    missing_keys = ALLOWED_MANIFEST_KEYS - set(manifest.keys())
    if missing_keys:
        raise CatalogValidationError(
            f"Missing required fields in {bot_dir / 'bot.json'}: {sorted(missing_keys)}"
        )

    bot_id = manifest["id"]
    if not isinstance(bot_id, str) or not SLUG_RE.match(bot_id):
        raise CatalogValidationError(
            f"Invalid bot id {bot_id!r} (must match {SLUG_RE.pattern}): {bot_dir}"
        )
    if bot_id != bot_dir.name:
        raise CatalogValidationError(
            f"Bot directory name {bot_dir.name!r} does not match manifest id {bot_id!r}"
        )

    version = manifest["version"]
    if not isinstance(version, str) or not SEMVER_RE.match(version):
        raise CatalogValidationError(f"Invalid semver version {version!r} in {bot_dir}")

    category = manifest["category"]
    if not isinstance(category, str) or category not in ALLOWED_CATEGORIES:
        raise CatalogValidationError(
            f"Invalid category {category!r} in {bot_dir}; allowed: {sorted(ALLOWED_CATEGORIES)}"
        )

    avatar = manifest["avatar"]
    if not isinstance(avatar, str) or avatar not in OFFICIAL_AVATARS:
        raise CatalogValidationError(
            f"Invalid avatar {avatar!r} in {bot_dir}; must be an official ow-* portrait ID"
        )

    read_only = manifest["read_only"]
    if not isinstance(read_only, bool):
        raise CatalogValidationError(f"read_only must be a boolean in {bot_dir}")

    tags = manifest["tags"]
    if not isinstance(tags, list) or not tags or len(tags) > 10:
        raise CatalogValidationError(f"tags must be a non-empty list (max 10) in {bot_dir}")
    seen_tags: set[str] = set()
    for tag in tags:
        if not isinstance(tag, str) or not TAG_RE.match(tag):
            raise CatalogValidationError(
                f"Invalid tag {tag!r} in {bot_dir} (must match {TAG_RE.pattern})"
            )
        if tag in seen_tags:
            raise CatalogValidationError(f"Duplicate tag {tag!r} in {bot_dir}")
        seen_tags.add(tag)

    locales = manifest["locales"]
    if not isinstance(locales, dict):
        raise CatalogValidationError(f"locales must be an object in {bot_dir}")
    for required_locale in REQUIRED_LOCALES:
        if required_locale not in locales:
            raise CatalogValidationError(
                f"Missing required locale {required_locale!r} in {bot_dir / 'bot.json'}"
            )

    validated_locales: dict[str, dict[str, str]] = {}
    for locale_key in sorted(locales.keys()):
        entry = locales[locale_key]
        if not isinstance(locale_key, str) or not locale_key.strip():
            raise CatalogValidationError(f"Invalid locale key {locale_key!r} in {bot_dir}")
        if not isinstance(entry, dict):
            raise CatalogValidationError(
                f"Locale entry {locale_key!r} must be an object in {bot_dir}"
            )
        extra_locale_keys = set(entry.keys()) - ALLOWED_LOCALE_KEYS
        missing_locale_keys = ALLOWED_LOCALE_KEYS - set(entry.keys())
        if extra_locale_keys or missing_locale_keys:
            raise CatalogValidationError(
                f"Locale entry {locale_key!r} in {bot_dir} must contain exactly name and description"
            )
        name = entry["name"]
        description = entry["description"]
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 64:
            raise CatalogValidationError(
                f"Invalid locale {locale_key!r} name in {bot_dir}"
            )
        if (
            not isinstance(description, str)
            or not description.strip()
            or len(description.strip()) > 240
        ):
            raise CatalogValidationError(
                f"Invalid locale {locale_key!r} description in {bot_dir}"
            )
        validated_locales[locale_key] = {
            "name": name.strip(),
            "description": description.strip(),
        }

    return {
        "id": bot_id,
        "version": version,
        "category": category,
        "avatar": avatar,
        "read_only": read_only,
        "tags": list(tags),
        "locales": validated_locales,
    }


def _check_no_symlinks_in_tree(root: Path) -> None:
    _reject_symlink(root)
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        current = Path(dirpath)
        for name in dirnames:
            _reject_symlink(current / name)
        for name in filenames:
            _reject_symlink(current / name)


def _load_skills(bot_dir: Path) -> list[dict[str, Any]]:
    skills_root = bot_dir / "skills"
    if not skills_root.exists():
        return []
    _reject_symlink(skills_root)
    if not skills_root.is_dir():
        raise CatalogValidationError(f"skills must be a directory: {skills_root}")

    skills: list[dict[str, Any]] = []
    entries = sorted(skills_root.iterdir(), key=lambda p: p.name)
    for skill_dir in entries:
        _reject_symlink(skill_dir)
        if not skill_dir.is_dir():
            raise CatalogValidationError(
                f"Only skill directories are allowed directly under skills/: {skill_dir}"
            )
        slug = skill_dir.name
        if not SLUG_RE.match(slug):
            raise CatalogValidationError(
                f"Invalid skill slug {slug!r} (must match {SLUG_RE.pattern}): {skill_dir}"
            )

        _check_no_symlinks_in_tree(skill_dir)

        skill_md_path = skill_dir / "SKILL.md"
        skill_content = _read_utf8_text_file(skill_md_path, MAX_SKILL_BYTES, "SKILL.md")
        frontmatter, body = parse_skill_frontmatter(skill_content, skill_md_path)
        name = frontmatter.get("name", "").strip()
        display_name = frontmatter.get("title", "").strip() or name
        description = frontmatter.get("description", "").strip()
        if not name:
            raise CatalogValidationError(f"SKILL.md frontmatter missing 'name': {skill_md_path}")
        if name != slug:
            raise CatalogValidationError(
                f"SKILL.md frontmatter name {name!r} must match directory slug {slug!r}: {skill_md_path}"
            )
        if not description:
            raise CatalogValidationError(
                f"SKILL.md frontmatter missing 'description': {skill_md_path}"
            )
        if not body:
            raise CatalogValidationError(f"SKILL.md body must not be empty: {skill_md_path}")

        skill_locales: dict[str, dict[str, str]] = {
            "en": {
                "name": display_name,
                "description": description,
                "content": skill_content,
            }
        }
        locale_skill_files: set[Path] = {skill_md_path}
        for child in sorted(skill_dir.iterdir(), key=lambda p: p.name):
            _reject_symlink(child)
            if not child.is_file():
                continue
            if child.name.startswith("SKILL.") and child.name.endswith(".md") and child.name != "SKILL.md":
                locale_code = child.name[len("SKILL.") : -len(".md")]
                if not locale_code.strip():
                    raise CatalogValidationError(f"Invalid localized skill filename: {child}")
                loc_content = _read_utf8_text_file(child, MAX_SKILL_BYTES, child.name)
                loc_fm, loc_body = parse_skill_frontmatter(loc_content, child)
                loc_name = loc_fm.get("title", "").strip() or loc_fm.get("name", "").strip()
                loc_desc = loc_fm.get("description", "").strip()
                if not loc_name or not loc_desc or not loc_body:
                    raise CatalogValidationError(
                        f"Localized skill {child} must have non-empty frontmatter name, description, and body"
                    )
                skill_locales[locale_code] = {
                    "name": loc_name,
                    "description": loc_desc,
                    "content": loc_content,
                }
                locale_skill_files.add(child)

        resources: dict[str, str] = {}
        resource_files: list[Path] = []
        for dirpath, dirnames, filenames in os.walk(skill_dir, followlinks=False):
            dirnames.sort()
            filenames.sort()
            current = Path(dirpath)
            for filename in filenames:
                file_path = current / filename
                _reject_symlink(file_path)
                if file_path in locale_skill_files:
                    continue
                resource_files.append(file_path)

        for resource_path in sorted(
            resource_files, key=lambda p: p.relative_to(skill_dir).as_posix()
        ):
            suffix = resource_path.suffix.lower()
            if suffix in DISALLOWED_SKILL_EXTENSIONS:
                raise CatalogValidationError(
                    f"Executable or script extension {suffix!r} is not allowed inside skills/: {resource_path}"
                )
            rel_posix = resource_path.relative_to(skill_dir).as_posix()
            resources[rel_posix] = _read_utf8_text_file(
                resource_path, MAX_RESOURCE_BYTES, "skill resource"
            )

        skills.append(
            {
                "id": slug,
                "name": display_name,
                "description": description,
                "content": skill_content,
                "locales": dict(sorted(skill_locales.items())),
                "resources": resources,
            }
        )

    return skills


def compute_bot_digest(bot_payload: dict[str, Any]) -> str:
    """Compute deterministic SHA-256 hex digest over canonical bot metadata, prompts, and skills."""
    canonical = {
        "id": bot_payload["id"],
        "version": bot_payload["version"],
        "category": bot_payload["category"],
        "avatar": bot_payload["avatar"],
        "read_only": bot_payload["read_only"],
        "tags": bot_payload["tags"],
        "locales": bot_payload["locales"],
        "skills": bot_payload["skills"],
    }
    encoded = json.dumps(
        canonical,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def load_bot(bot_dir: Path) -> dict[str, Any]:
    """Validate and load a single bot package directory."""
    _reject_symlink(bot_dir)
    if not bot_dir.is_dir():
        raise CatalogValidationError(f"Expected bot directory: {bot_dir}")
    _check_no_symlinks_in_tree(bot_dir)

    manifest_path = bot_dir / "bot.json"
    manifest_text = _read_utf8_text_file(manifest_path, MAX_MANIFEST_BYTES, "bot.json")
    try:
        raw_manifest = json.loads(manifest_text)
    except json.JSONDecodeError as exc:
        raise CatalogValidationError(f"Invalid JSON in {manifest_path}: {exc}") from exc

    manifest = _validate_manifest(raw_manifest, bot_dir)

    locales_out: dict[str, dict[str, str]] = {}
    expected_prompt_files: set[str] = set()
    for locale_key, locale_meta in manifest["locales"].items():
        prompt_filename = f"PROMPT.{locale_key}.md"
        expected_prompt_files.add(prompt_filename)
        prompt_path = bot_dir / prompt_filename
        instructions = _read_utf8_text_file(prompt_path, MAX_PROMPT_BYTES, prompt_filename)
        if not instructions.strip():
            raise CatalogValidationError(f"Prompt file must not be empty: {prompt_path}")
        locales_out[locale_key] = {
            "name": locale_meta["name"],
            "description": locale_meta["description"],
            "instructions": instructions,
        }

    # Guard against stray files at the bot root directory.
    allowed_root_entries = {"bot.json", "skills"} | expected_prompt_files
    for child in sorted(bot_dir.iterdir(), key=lambda p: p.name):
        _reject_symlink(child)
        if child.name not in allowed_root_entries:
            raise CatalogValidationError(
                f"Unexpected entry in bot package root {bot_dir}: {child.name}"
            )

    skills = _load_skills(bot_dir)

    bot_payload: dict[str, Any] = {
        "id": manifest["id"],
        "version": manifest["version"],
        "category": manifest["category"],
        "avatar": manifest["avatar"],
        "read_only": manifest["read_only"],
        "tags": manifest["tags"],
        "digest": "",
        "locales": locales_out,
        "skills": skills,
    }
    bot_payload["digest"] = compute_bot_digest(bot_payload)
    return bot_payload


def _resolve_generated_at(explicit: str | None) -> str:
    if explicit:
        return explicit
    source_epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if source_epoch is not None:
        timestamp = dt.datetime.fromtimestamp(int(source_epoch), tz=dt.timezone.utc)
    else:
        timestamp = dt.datetime.now(tz=dt.timezone.utc)
    return timestamp.strftime("%Y-%m-%dT%H:%M:%SZ")


def build_catalog(
    bots_dir: Path,
    *,
    repository: str = DEFAULT_REPOSITORY,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Validate all bot packages under bots_dir and return the catalog dict."""
    _reject_symlink(bots_dir)
    if not bots_dir.is_dir():
        raise CatalogValidationError(f"Bots directory does not exist: {bots_dir}")

    bot_dirs: list[Path] = []
    for entry in sorted(bots_dir.iterdir(), key=lambda p: p.name):
        _reject_symlink(entry)
        if not entry.is_dir():
            raise CatalogValidationError(
                f"Unexpected non-directory entry under bots/: {entry}"
            )
        bot_dirs.append(entry)

    if not bot_dirs:
        raise CatalogValidationError(f"No bot packages found in {bots_dir}")

    bots: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for bot_dir in bot_dirs:
        bot = load_bot(bot_dir)
        if bot["id"] in seen_ids:
            raise CatalogValidationError(f"Duplicate bot id: {bot['id']}")
        seen_ids.add(bot["id"])
        bots.append(bot)

    bots.sort(key=lambda item: item["id"])

    return {
        "schema_version": SCHEMA_VERSION,
        "repository": repository,
        "generated_at": _resolve_generated_at(generated_at),
        "bots": bots,
    }


def main(argv: list[str] | None = None) -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Validate Sailry Bot packages and build dist/catalog.json."
    )
    parser.add_argument(
        "--bots-dir",
        type=Path,
        default=repo_root / "bots",
        help="Path to bots directory (default: <repo>/bots).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Write generated catalog JSON to this path (e.g. dist/catalog.json).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate all bot packages without writing an output file.",
    )
    parser.add_argument(
        "--repository",
        default=DEFAULT_REPOSITORY,
        help="Repository URL recorded in the catalog manifest.",
    )
    parser.add_argument(
        "--generated-at",
        default=None,
        help="Optional ISO-8601 UTC timestamp override for generated_at.",
    )
    args = parser.parse_args(argv)

    try:
        catalog = build_catalog(
            args.bots_dir,
            repository=args.repository,
            generated_at=args.generated_at,
        )
    except CatalogValidationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    bot_count = len(catalog["bots"])
    skill_count = sum(len(bot["skills"]) for bot in catalog["bots"])

    if args.check:
        target = args.output if args.output is not None else (repo_root / "dist" / "catalog.json")
        if args.bots_dir == (repo_root / "bots") or args.output is not None:
            if not target.is_file():
                print(f"ERROR: catalog file missing: {target}", file=sys.stderr)
                return 1
            try:
                existing = json.loads(target.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                print(f"ERROR: invalid JSON in {target}: {exc}", file=sys.stderr)
                return 1
            expected = dict(catalog)
            expected["generated_at"] = existing.get("generated_at", expected["generated_at"])
            expected_serialized = json.dumps(expected, indent=2, ensure_ascii=False) + "\n"
            actual_serialized = target.read_text(encoding="utf-8")
            if actual_serialized != expected_serialized:
                print(
                    f"ERROR: {target} is out of date; run: python3 scripts/build_catalog.py --output dist/catalog.json",
                    file=sys.stderr,
                )
                return 1
        print(f"OK: validated {bot_count} bots and {skill_count} skills.")
        return 0

    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        serialized = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
        args.output.write_text(serialized, encoding="utf-8")
        print(
            f"Wrote {args.output} ({bot_count} bots, {skill_count} skills)."
        )
        return 0

    print(f"OK: validated {bot_count} bots and {skill_count} skills (no --output specified).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
