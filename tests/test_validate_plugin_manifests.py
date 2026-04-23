from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.validate_plugin_manifests import validate


REQUIRED_FIELDS = ("name", "description", "version", "author", "repository", "license", "skills")
PARITY_FIELDS = ("name", "description", "version", "repository", "license")


def write_manifest(root: Path, relative_path: str, **overrides: object) -> None:
    manifest = {
        "name": "fabric-semantic-model",
        "description": (
            "Build, validate, and manage Microsoft Fabric semantic models using TMDL "
            "with AI-assisted DAX authoring and model design"
        ),
        "version": "0.1.1",
        "author": {"name": "Accelerate Data"},
        "repository": "https://github.com/accelerate-data/fabric-semantic-model",
        "license": "Elastic-2.0",
        "skills": "./skills",
    }
    manifest.update(overrides)
    path = root / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest), encoding="utf-8")


def write_valid_pair(root: Path) -> None:
    write_manifest(root, ".claude-plugin/plugin.json")
    write_manifest(root, ".codex-plugin/plugin.json", skills="./skills/")


class ManifestValidationTests(unittest.TestCase):
    def test_valid_manifest_pair_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_valid_pair(root)

            self.assertEqual(validate(root), [])

    def test_codex_name_must_match_plugin_identity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_valid_pair(root)
            write_manifest(root, ".codex-plugin/plugin.json", name="ad-fabric")

            errors = validate(root)

        self.assertIn(".codex-plugin/plugin.json: expected name 'fabric-semantic-model', found 'ad-fabric'", errors)
        self.assertIn("manifest mismatch: 'name' differs between Claude and Codex", errors)

    def test_codex_version_is_required(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_valid_pair(root)
            codex_path = root / ".codex-plugin/plugin.json"
            codex = json.loads(codex_path.read_text(encoding="utf-8"))
            del codex["version"]
            codex_path.write_text(json.dumps(codex), encoding="utf-8")

            errors = validate(root)

        self.assertIn(".codex-plugin/plugin.json: missing required field 'version'", errors)
        self.assertIn(".codex-plugin/plugin.json: version must be a semver string like 1.2.3", errors)

    def test_required_fields_are_required_in_both_manifests(self) -> None:
        for manifest_path in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
            for field in REQUIRED_FIELDS:
                with self.subTest(manifest_path=manifest_path, field=field):
                    with tempfile.TemporaryDirectory() as tmp_dir:
                        root = Path(tmp_dir)
                        write_valid_pair(root)
                        path = root / manifest_path
                        manifest = json.loads(path.read_text(encoding="utf-8"))
                        del manifest[field]
                        path.write_text(json.dumps(manifest), encoding="utf-8")

                        errors = validate(root)

                    self.assertIn(f"{manifest_path}: missing required field '{field}'", errors)

    def test_invalid_skills_path_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_valid_pair(root)
            write_manifest(root, ".codex-plugin/plugin.json", skills="./fabric-skills")

            errors = validate(root)

        self.assertIn(".codex-plugin/plugin.json: skills must point to './skills'", errors)

    def test_repeated_trailing_slash_skills_path_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_valid_pair(root)
            write_manifest(root, ".codex-plugin/plugin.json", skills="./skills//")

            errors = validate(root)

        self.assertIn(".codex-plugin/plugin.json: skills must point to './skills'", errors)

    def test_manifest_parity_fields_must_match(self) -> None:
        for field in PARITY_FIELDS:
            with self.subTest(field=field):
                with tempfile.TemporaryDirectory() as tmp_dir:
                    root = Path(tmp_dir)
                    write_valid_pair(root)
                    write_manifest(root, ".codex-plugin/plugin.json", **{field: f"different-{field}"})

                    errors = validate(root)

                self.assertIn(f"manifest mismatch: '{field}' differs between Claude and Codex", errors)

    def test_semver_parsing_failure_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_valid_pair(root)
            write_manifest(root, ".codex-plugin/plugin.json", version="0.1")

            errors = validate(root)

        self.assertIn(".codex-plugin/plugin.json: version must be a semver string like 1.2.3", errors)
        self.assertIn("manifest mismatch: 'version' differs between Claude and Codex", errors)


if __name__ == "__main__":
    unittest.main()
