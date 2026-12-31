"""Records without an envelope may use only the schemas in ``scripts/local_record_schemas.py``."""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
sys.path.append(str(REPO_ROOT / "scripts"))

import bootstrap_validate  # noqa: E402
from validate import load_schemas, validate_records, validator_for  # noqa: E402


class LocalRecordSchemaRoutingTests(unittest.TestCase):
    def make_root(self, record: dict) -> Path:
        temporary = tempfile.TemporaryDirectory(prefix="museum-local-schema-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name).resolve()
        shutil.copytree(REPO_ROOT / "schemas", root / "schemas")
        (root / "records").mkdir()
        (root / "records" / "sample.json").write_text(json.dumps(record) + "\n", encoding="utf-8")
        return root

    def bootstrap_error(self, root: Path) -> str:
        """Return the message of the bootstrap schema check, or an empty string if it passes."""
        stderr = io.StringIO()
        with patch.object(bootstrap_validate, "ROOT", root), contextlib.redirect_stderr(stderr):
            loaded = bootstrap_validate.load_json_files()
            try:
                bootstrap_validate.check_declared_schemas(loaded)
            except SystemExit:
                return stderr.getvalue()
        return ""

    def assert_rejected(self, record: dict) -> None:
        root = self.make_root(record)
        with self.subTest(validator="validate.py"):
            self.assertTrue(any("sample.json" in issue for issue in validate_records(root)))
        with self.subTest(validator="bootstrap_validate.py"):
            self.assertIn("sample.json", self.bootstrap_error(root))

    def test_unlisted_record_type_cannot_choose_a_definitions_only_schema(self) -> None:
        self.assert_rejected(
            {"$schema": "../schemas/common.schema.json", "record_type": "SAMPLE_UNLISTED", "sample": 1}
        )

    def test_missing_record_type_cannot_choose_a_definitions_only_schema(self) -> None:
        self.assert_rejected({"$schema": "../schemas/common.schema.json", "sample": 1})

    def test_unlisted_record_type_cannot_choose_a_data_file_as_schema(self) -> None:
        self.assert_rejected(
            {"$schema": "../schemas/controlled-vocabularies.json", "record_type": "SAMPLE_UNLISTED", "sample": 1}
        )

    def test_listed_local_schema_is_still_accepted(self) -> None:
        source = REPO_ROOT / "records/publication/about-classes.json"
        record = json.loads(source.read_text(encoding="utf-8"))
        record["$schema"] = "../schemas/about-classes.schema.json"
        root = self.make_root(record)
        self.assertEqual([], validate_records(root))
        self.assertEqual("", self.bootstrap_error(root))

    def test_listed_local_schema_still_rejects_an_unknown_field(self) -> None:
        source = REPO_ROOT / "records/publication/about-classes.json"
        record = json.loads(source.read_text(encoding="utf-8"))
        record["$schema"] = "../schemas/about-classes.schema.json"
        record["sample"] = 1
        self.assert_rejected(record)

    def test_list_matches_the_schemas_used_by_records_without_an_envelope(self) -> None:
        used = set()
        for path in (REPO_ROOT / "records").rglob("*.json"):
            declared = json.loads(path.read_text(encoding="utf-8"))["$schema"]
            if declared != bootstrap_validate.OFFCHAIN_ENVELOPE_SCHEMA:
                used.add((path.parent / declared).resolve().name)
        from local_record_schemas import LOCAL_RECORD_SCHEMAS

        self.assertEqual(used, set(LOCAL_RECORD_SCHEMAS))

    def test_every_listed_schema_rejects_an_empty_object(self) -> None:
        from local_record_schemas import LOCAL_RECORD_SCHEMAS

        _vocabularies, _envelope, store = load_schemas(REPO_ROOT)
        for name in sorted(LOCAL_RECORD_SCHEMAS):
            with self.subTest(schema=name):
                schema = json.loads((REPO_ROOT / "schemas" / name).read_text(encoding="utf-8"))
                self.assertFalse(validator_for(schema, store).is_valid({}))


if __name__ == "__main__":
    unittest.main()
