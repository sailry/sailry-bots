#!/usr/bin/env python3
"""Unit tests for the Sailry Bot catalog builder and validator."""

from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
import unittest

import build_catalog as bc

REPO_ROOT = Path(__file__).resolve().parent.parent
BOTS_DIR = REPO_ROOT / "bots"


def _create_valid_bot(
    root: Path,
    *,
    bot_id: str = "sample-bot",
    manifest_overrides: dict | None = None,
    prompt_zh: str = "# 示例助手\n\n保持清晰与克制。\n",
    prompt_en: str = "# Sample Bot\n\nStay crisp and grounded.\n",
    skill_slug: str = "sample-skill",
    skill_content: str | None = None,
) -> Path:
    bot_dir = root / bot_id
    bot_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "id": bot_id,
        "version": "1.0.0",
        "category": "general",
        "avatar": "ow-bear-panda",
        "read_only": False,
        "tags": ["planning"],
        "locales": {
            "zh-CN": {
                "name": "示例助手",
                "description": "用于测试目录校验的示例角色",
            },
            "en": {
                "name": "Sample Bot",
                "description": "Sample persona for catalog validation tests",
            },
        },
    }
    if manifest_overrides:
        manifest.update(manifest_overrides)
    (bot_dir / "bot.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (bot_dir / "PROMPT.zh-CN.md").write_text(prompt_zh, encoding="utf-8")
    (bot_dir / "PROMPT.en.md").write_text(prompt_en, encoding="utf-8")

    skill_dir = bot_dir / "skills" / skill_slug
    skill_dir.mkdir(parents=True, exist_ok=True)
    if skill_content is None:
        skill_content = (
            f"---\nname: {skill_slug}\n"
            "description: Sample declarative skill for unit testing.\n---\n"
            "# Sample Skill\n\nFollow the checklist.\n"
        )
    (skill_dir / "SKILL.md").write_text(skill_content, encoding="utf-8")
    return bot_dir


class OfficialCatalogTests(unittest.TestCase):
    def test_official_catalog_builds_all_official_bots_and_curated_skills(self) -> None:
        catalog = bc.build_catalog(BOTS_DIR, generated_at="2026-12-02T00:00:00Z")
        self.assertEqual(catalog["schema_version"], 1)
        self.assertEqual(catalog["repository"], "https://github.com/sailry/sailry-bots")
        self.assertEqual(catalog["generated_at"], "2026-12-02T00:00:00Z")

        bots = {bot["id"]: bot for bot in catalog["bots"]}
        expected_avatars = {
            "general-assistant": "ow-bear-panda",
            "fullstack-engineer": "ow-fox-orange",
            "frontend-engineer": "ow-cat-tabby",
            "backend-engineer": "ow-bear-polar",
            "bug-hunter": "ow-hedgehog-cinnamon",
            "code-reviewer": "ow-dog-husky",
            "tech-architect": "ow-owl-barn",
            "security-auditor": "ow-ferret-sable",
            "ui-designer": "ow-cat-siamese",
            "product-manager": "ow-dog-shiba",
            "qa-engineer": "ow-beaver-american",
            "ops-triage": "ow-penguin-emperor",
            "researcher-writer": "ow-deer-fawn",
        }
        self.assertEqual(set(bots.keys()), set(expected_avatars.keys()))

        total_skills = 0
        prompt_only_bots = 0
        forbidden_tool_names = ("run_command", "edit_file", "dispatch_project_task")

        for bot_id, bot in bots.items():
            self.assertEqual(bot["avatar"], expected_avatars[bot_id])
            self.assertFalse(bot["read_only"], f"{bot_id} must not be read-only")
            self.assertEqual(len(bot["digest"]), 64)
            self.assertRegex(bot["digest"], r"^[0-9a-f]{64}$")
            self.assertIn("zh-CN", bot["locales"])
            self.assertIn("en", bot["locales"])
            for loc in ("zh-CN", "en"):
                instructions = bot["locales"][loc]["instructions"]
                self.assertTrue(instructions.strip())
                for tool_name in forbidden_tool_names:
                    self.assertNotIn(tool_name, instructions)
            if len(bot["skills"]) == 0:
                prompt_only_bots += 1
            total_skills += len(bot["skills"])

        self.assertEqual(total_skills, 10)
        self.assertEqual(prompt_only_bots, 3)

    def test_digest_is_deterministic_and_sensitive_to_changes(self) -> None:
        first = bc.build_catalog(BOTS_DIR, generated_at="2026-12-02T00:00:00Z")
        second = bc.build_catalog(BOTS_DIR, generated_at="2026-12-03T12:34:56Z")
        self.assertEqual(
            [b["digest"] for b in first["bots"]],
            [b["digest"] for b in second["bots"]],
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bot_dir = _create_valid_bot(root)
            d1 = bc.build_catalog(root)["bots"][0]["digest"]
            (bot_dir / "PROMPT.en.md").write_text("# Sample Bot\n\nUpdated.\n", encoding="utf-8")
            d2 = bc.build_catalog(root)["bots"][0]["digest"]
            self.assertNotEqual(d1, d2)

    def test_cli_check_and_output(self) -> None:
        self.assertEqual(bc.main(["--bots-dir", str(BOTS_DIR), "--check"]), 0)
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "dist" / "catalog.json"
            code = bc.main(
                [
                    "--bots-dir",
                    str(BOTS_DIR),
                    "--output",
                    str(out_path),
                    "--generated-at",
                    "2026-12-02T00:00:00Z",
                ]
            )
            self.assertEqual(code, 0)
            payload = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["bots"]), 13)


class ValidationRuleTests(unittest.TestCase):
    def test_rejects_invalid_id_and_dir_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _create_valid_bot(root, bot_id="Bad_ID")
            with self.assertRaises(bc.CatalogValidationError):
                bc.build_catalog(root)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _create_valid_bot(root, bot_id="folder-one", manifest_overrides={"id": "folder-two"})
            with self.assertRaises(bc.CatalogValidationError):
                bc.build_catalog(root)

    def test_rejects_invalid_semver_category_and_avatar(self) -> None:
        for override in (
            {"version": "1.0"},
            {"version": "v1.0.0"},
            {"category": "unsupported"},
            {"avatar": "ow-invented"},
            {"avatar": "bot-cat-teal"},
        ):
            with self.subTest(override=override):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    _create_valid_bot(root, manifest_overrides=override)
                    with self.assertRaises(bc.CatalogValidationError):
                        bc.build_catalog(root)

    def test_rejects_missing_required_locale_or_prompt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _create_valid_bot(
                root,
                manifest_overrides={
                    "locales": {"en": {"name": "Only EN", "description": "Missing zh-CN"}}
                },
            )
            with self.assertRaises(bc.CatalogValidationError):
                bc.build_catalog(root)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bot_dir = _create_valid_bot(root)
            (bot_dir / "PROMPT.zh-CN.md").unlink()
            with self.assertRaises(bc.CatalogValidationError):
                bc.build_catalog(root)

    def test_rejects_oversized_prompt_skill_and_resource(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _create_valid_bot(root, prompt_en="a" * (bc.MAX_PROMPT_BYTES + 1))
            with self.assertRaises(bc.CatalogValidationError):
                bc.build_catalog(root)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            oversized_skill = (
                "---\nname: sample-skill\ndescription: Oversized.\n---\n"
                + ("x" * (bc.MAX_SKILL_BYTES + 1))
            )
            _create_valid_bot(root, skill_content=oversized_skill)
            with self.assertRaises(bc.CatalogValidationError):
                bc.build_catalog(root)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bot_dir = _create_valid_bot(root)
            ref = bot_dir / "skills" / "sample-skill" / "references" / "big.md"
            ref.parent.mkdir(parents=True, exist_ok=True)
            ref.write_text("z" * (bc.MAX_RESOURCE_BYTES + 1), encoding="utf-8")
            with self.assertRaises(bc.CatalogValidationError):
                bc.build_catalog(root)

    def test_embeds_valid_text_skill_resources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bot_dir = _create_valid_bot(root)
            ref = bot_dir / "skills" / "sample-skill" / "references" / "checklist.md"
            ref.parent.mkdir(parents=True, exist_ok=True)
            ref.write_text("- item one\n", encoding="utf-8")

            catalog = bc.build_catalog(root)
            skill = catalog["bots"][0]["skills"][0]
            self.assertEqual(skill["resources"], {"references/checklist.md": "- item one\n"})

    def test_rejects_binary_and_non_utf8_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bot_dir = _create_valid_bot(root)
            ref = bot_dir / "skills" / "sample-skill" / "references" / "blob.txt"
            ref.parent.mkdir(parents=True, exist_ok=True)
            ref.write_bytes(b"hello\x00world")
            with self.assertRaises(bc.CatalogValidationError):
                bc.build_catalog(root)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bot_dir = _create_valid_bot(root)
            (bot_dir / "PROMPT.en.md").write_bytes(b"\xff\xfe\xfd")
            with self.assertRaises(bc.CatalogValidationError):
                bc.build_catalog(root)

    def test_rejects_executable_script_extensions_in_skills(self) -> None:
        for ext in (".sh", ".py", ".exe", ".bat", ".ps1", ".SH"):
            with self.subTest(ext=ext):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    bot_dir = _create_valid_bot(root)
                    script = bot_dir / "skills" / "sample-skill" / f"helper{ext}"
                    script.write_text("echo nope\n", encoding="utf-8")
                    with self.assertRaises(bc.CatalogValidationError):
                        bc.build_catalog(root)

    def test_rejects_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bot_dir = _create_valid_bot(root)
            outside = root / "outside.txt"
            outside.write_text("secret\n", encoding="utf-8")
            link = bot_dir / "skills" / "sample-skill" / "notes.md"
            os.symlink(outside, link)
            with self.assertRaises(bc.CatalogValidationError):
                bc.build_catalog(root)

    def test_rejects_invalid_skill_frontmatter(self) -> None:
        bad_skills = [
            "# Missing frontmatter\n",
            "---\nname: sample-skill\n---\nBody without description.\n",
            "---\nname: wrong-slug\ndescription: Mismatched.\n---\nBody.\n",
            "---\nname: sample-skill\ndescription: Missing close.\n# Body\n",
        ]
        for content in bad_skills:
            with self.subTest(content=content[:30]):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    _create_valid_bot(root, skill_content=content)
                    with self.assertRaises(bc.CatalogValidationError):
                        bc.build_catalog(root)


if __name__ == "__main__":
    unittest.main()
