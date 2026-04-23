from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.check_plugin_version_bump import parse_semver, validate_version_bump


def write_manifest(root: Path, relative_path: str, version: object) -> None:
    manifest = {
        "name": "fabric-semantic-model",
        "version": version,
    }
    path = root / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest), encoding="utf-8")


def write_pair(root: Path, version: object, codex_version: object | None = None) -> None:
    write_manifest(root, ".claude-plugin/plugin.json", version)
    write_manifest(root, ".codex-plugin/plugin.json", version if codex_version is None else codex_version)


class VersionBumpTests(unittest.TestCase):
    def test_parse_semver(self) -> None:
        self.assertEqual(parse_semver("1.2.3"), (1, 2, 3))

    def test_parse_semver_rejects_non_semver(self) -> None:
        with self.assertRaises(ValueError):
            parse_semver("1.2")

    def test_validate_version_bump_passes_when_current_version_is_greater(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_pair(root, "0.1.1")

            with patch(
                "scripts.check_plugin_version_bump.git_show_json",
                return_value={"version": "0.1.0"},
            ):
                errors = validate_version_bump("origin/main", root)

        self.assertEqual(errors, [])

    def test_validate_version_bump_rejects_mismatched_manifest_versions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_pair(root, "0.1.1", codex_version="0.1.0")

            errors = validate_version_bump("origin/main", root)

        self.assertIn("Claude and Codex plugin versions must match: '0.1.1' != '0.1.0'", errors)

    def test_validate_version_bump_rejects_equal_version_to_base(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_pair(root, "0.1.1")

            with patch(
                "scripts.check_plugin_version_bump.git_show_json",
                return_value={"version": "0.1.1"},
            ):
                errors = validate_version_bump("origin/main", root)

        self.assertIn("plugin version was not bumped or was downgraded (base 0.1.1, current 0.1.1)", errors)

    def test_validate_version_bump_rejects_downgrade_from_base(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_pair(root, "0.1.0")

            with patch(
                "scripts.check_plugin_version_bump.git_show_json",
                return_value={"version": "0.1.1"},
            ):
                errors = validate_version_bump("origin/main", root)

        self.assertIn("plugin version was not bumped or was downgraded (base 0.1.1, current 0.1.0)", errors)

    def test_validate_version_bump_rejects_invalid_current_version(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_pair(root, "0.1")

            errors = validate_version_bump("origin/main", root)

        self.assertIn("invalid semver version: '0.1'", errors)

    def test_validate_version_bump_rejects_invalid_base_version(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_pair(root, "0.1.1")

            with patch(
                "scripts.check_plugin_version_bump.git_show_json",
                return_value={"version": "0.1"},
            ):
                errors = validate_version_bump("origin/main", root)

        self.assertIn("invalid semver version: '0.1'", errors)

    def test_validate_version_bump_rejects_missing_base_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            write_pair(root, "0.1.1")

            with patch("scripts.check_plugin_version_bump.git_show_json", return_value=None):
                errors = validate_version_bump("origin/main", root)

        self.assertIn("origin/main:.claude-plugin/plugin.json: manifest is missing or unreadable", errors)


if __name__ == "__main__":
    unittest.main()
