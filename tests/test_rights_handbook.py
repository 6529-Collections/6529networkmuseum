from __future__ import annotations

import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.validate_rights_handbook import ROOT, validate


class RightsHandbookValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        for relative in (
            "docs/rights",
            "schemas/rights-expression-registry.schema.json",
            "records/institutional-practice/rights-and-licenses.md",
            "records/institutional-practice/rights-for-artists.md",
            "records/institutional-practice/rights-for-collectors.md",
            *(path.relative_to(ROOT).as_posix() for path in sorted(ROOT.glob("records/*/*/rights"))),
        ):
            source = ROOT / relative
            destination = self.root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            if source.is_dir():
                shutil.copytree(source, destination)
            else:
                shutil.copy2(source, destination)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    @property
    def registry_path(self) -> Path:
        return self.root / "docs/rights/registry.json"

    def mutate_registry(self, mutate) -> None:
        registry = json.loads(self.registry_path.read_text(encoding="utf-8"))
        mutate(registry)
        self.registry_path.write_text(
            json.dumps(registry, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def test_canonical_registry_passes(self) -> None:
        self.assertEqual(validate(self.root), [])

    def test_legal_text_mutation_is_rejected(self) -> None:
        path = self.root / "docs/rights/legal-texts/cc-by-4.0.txt"
        path.write_bytes(path.read_bytes() + b"\nchanged\n")
        self.assertTrue(any("legal text digest mismatch" in issue for issue in validate(self.root)))

    def test_unknown_object_expression_is_rejected(self) -> None:
        self.mutate_registry(
            lambda registry: registry["object_assignments"][0].update(
                {"expression_id": "missing-license"}
            )
        )
        issues = validate(self.root)
        self.assertTrue(any("unknown rights expression" in issue for issue in issues))

    def test_casey_assignment_cannot_drift_from_reviewed_license(self) -> None:
        self.mutate_registry(
            lambda registry: registry["object_assignments"][0].update(
                {"expression_id": "cc0-1.0"}
            )
        )
        self.assertTrue(any("must match reviewed CC BY-NC 4.0" in issue for issue in validate(self.root)))

    def test_rightsstatements_uri_must_use_the_defined_http_form(self) -> None:
        def mutate(registry: dict) -> None:
            for expression in registry["expressions"]:
                if expression["id"] == "rightsstatements-inc":
                    expression["canonical_uri"] = "https://rightsstatements.org/vocab/InC/1.0/"

        self.mutate_registry(mutate)
        self.assertTrue(any("rightsstatements-inc: canonical_uri must be the http" in issue for issue in validate(self.root)))

    def test_rightsstatements_uri_must_name_its_own_term(self) -> None:
        def mutate(registry: dict) -> None:
            for expression in registry["expressions"]:
                if expression["id"] == "rightsstatements-inc":
                    expression["canonical_uri"] = "http://rightsstatements.org/vocab/NoC-US/1.0/"

        self.mutate_registry(mutate)
        self.assertTrue(any("rightsstatements-inc: canonical_uri must be the http" in issue for issue in validate(self.root)))

    def test_assignment_needs_an_expression_with_a_record_rule(self) -> None:
        def mutate(registry: dict) -> None:
            for row in registry["object_assignments"]:
                if row["object_id"] == "6529NM.2026.007.001":
                    row["expression_id"] = "public-domain-mark-1.0"

        self.mutate_registry(mutate)
        self.assertTrue(
            any("6529NM.2026.007.001: rights expression 'public-domain-mark-1.0' has no rule" in issue for issue in validate(self.root))
        )

    def test_every_rights_record_has_one_assignment(self) -> None:
        def mutate(registry: dict) -> None:
            registry["object_assignments"] = [
                row for row in registry["object_assignments"] if row["object_id"] != "6529NM.2026.007.083"
            ]

        self.mutate_registry(mutate)
        self.assertTrue(
            any("6529NM.2026.007.RIGHTS.083.json: rights record has no object assignment" in issue for issue in validate(self.root))
        )

    def test_in_copyright_and_license_assignments_follow_the_rights_record(self) -> None:
        def mutate(registry: dict) -> None:
            for row in registry["object_assignments"]:
                if row["object_id"] == "6529NM.2026.004.01":
                    row["expression_id"] = "rightsstatements-inc"
                if row["object_id"] == "6529NM.2026.007.001":
                    row["expression_id"] = "cc0-1.0"

        self.mutate_registry(mutate)
        issues = validate(self.root)
        self.assertTrue(any("6529NM.2026.004.01: In Copyright assignment contradicts" in issue for issue in issues), issues)
        self.assertTrue(any("6529NM.2026.007.001: rights record does not state assigned CC0 1.0 basis" in issue for issue in issues), issues)

    def test_rights_record_cannot_escape_accession_tree(self) -> None:
        rogue_path = self.root / "records/institutional-practice/rogue-rights.json"
        source_path = next(
            (self.root / "records/accessions/6529NM.2026.001/rights").glob("*.json")
        )
        shutil.copy2(source_path, rogue_path)
        self.mutate_registry(
            lambda registry: registry["object_assignments"][0].update(
                {
                    "rights_record_path":
                        "records/accessions/6529NM.2026.001/rights/../../../institutional-practice/rogue-rights.json"
                }
            )
        )
        issues = validate(self.root)
        self.assertTrue(
            any(
                "rights record is missing or escapes records/" in issue
                for issue in issues
            ),
            issues,
        )

    def test_keys_and_gates_cc0_stays_effective_and_assigned(self) -> None:
        def revert_note(registry: dict) -> None:
            registry["program_notes"][0]["effective_status"] = "conditional_not_yet_effective"

        self.mutate_registry(revert_note)
        self.assertTrue(any("Keys and Gates CC0 is effective" in issue for issue in validate(self.root)))

    def edit_rights_record(self, relative: str, change) -> None:
        path = self.root / relative
        record = json.loads(path.read_text(encoding="utf-8"))
        change(record["payload"])
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def test_a_licence_named_only_in_a_denial_is_not_a_licence(self) -> None:
        def deny(payload: dict) -> None:
            payload["basis"] += " No CC0 1.0 grant is documented."

        self.edit_rights_record("records/accessions/6529NM.2026.007/rights/6529NM.2026.007.RIGHTS.001.json", deny)
        self.assertEqual([], validate(self.root))

    def test_a_denied_licence_cannot_back_its_assignment(self) -> None:
        def deny(payload: dict) -> None:
            payload["basis"] += " No CC BY 4.0 grant is documented."

        def assign(registry: dict) -> None:
            for row in registry["object_assignments"]:
                if row["object_id"] == "6529NM.2026.007.001":
                    row["expression_id"] = "cc-by-4.0"

        self.edit_rights_record("records/accessions/6529NM.2026.007/rights/6529NM.2026.007.RIGHTS.001.json", deny)
        self.mutate_registry(assign)
        issues = validate(self.root)
        self.assertTrue(any("6529NM.2026.007.001: rights record does not state assigned CC BY 4.0 basis" in issue for issue in issues), issues)

    def test_a_licence_denied_after_its_name_is_not_a_licence(self) -> None:
        def deny_after(payload: dict) -> None:
            payload["basis"] += " CC BY 4.0 is not granted."

        def assign(registry: dict) -> None:
            for row in registry["object_assignments"]:
                if row["object_id"] == "6529NM.2026.007.001":
                    row["expression_id"] = "cc-by-4.0"

        self.edit_rights_record("records/accessions/6529NM.2026.007/rights/6529NM.2026.007.RIGHTS.001.json", deny_after)
        self.assertEqual([], validate(self.root))
        self.mutate_registry(assign)
        issues = validate(self.root)
        self.assertTrue(any("6529NM.2026.007.001: rights record does not state assigned CC BY 4.0 basis" in issue for issue in issues), issues)

    def test_in_copyright_rejects_an_affirmed_licence(self) -> None:
        def affirm(payload: dict) -> None:
            payload["basis"] += " The work is licensed under CC BY-NC 4.0."

        self.edit_rights_record("records/accessions/6529NM.2026.007/rights/6529NM.2026.007.RIGHTS.001.json", affirm)
        issues = validate(self.root)
        self.assertTrue(any("6529NM.2026.007.001: In Copyright assignment contradicts" in issue for issue in issues), issues)

    def test_cc0_assignment_requires_every_use_granted(self) -> None:
        def restrict(payload: dict) -> None:
            payload["grants"]["derivative_use"]["grant_status"] = "denied"

        self.edit_rights_record("records/accessions/6529NM.2026.004/rights/6529NM.2026.004.RIGHTS.01.json", restrict)
        issues = validate(self.root)
        self.assertTrue(any("6529NM.2026.004.01: CC0 1.0 assignment requires every grant" in issue for issue in issues), issues)

    def test_conflict_cover_is_assigned_cc0_through_its_own_record(self) -> None:
        registry = json.loads(self.registry_path.read_text(encoding="utf-8"))
        rows = [row for row in registry["object_assignments"] if row["object_id"] == "6529NM-MED-0004"]
        self.assertEqual(["cc0-1.0"], [row["expression_id"] for row in rows])
        record = json.loads((self.root / rows[0]["rights_record_path"]).read_text(encoding="utf-8"))["payload"]
        self.assertEqual("6529NM-MED-0004", record["object_id"])
        self.assertEqual("2026-08-06T13:19:28.882Z", record["effective_at"])
        self.assertIn("?drop=002bfa4f-8416-48bf-b35e-38f354e9a9f0", json.dumps(record["evidence_refs"]))

    def test_keys_and_gates_work_must_be_assigned_cc0(self) -> None:
        def mutate(registry: dict) -> None:
            for row in registry["object_assignments"]:
                if row["object_id"] == "6529NM-W-0017":
                    row["expression_id"] = "rightsstatements-inc"

        self.mutate_registry(mutate)
        issues = validate(self.root)
        self.assertTrue(any("6529NM-W-0017: Keys and Gates works are assigned CC0 1.0" in issue for issue in issues), issues)
        self.assertTrue(any("6529NM-W-0017: In Copyright assignment contradicts" in issue for issue in issues), issues)

    def test_no_public_license_cannot_become_a_display_ban(self) -> None:
        def mutate(registry: dict) -> None:
            expression = next(
                item for item in registry["expressions"]
                if item["id"] == "in-copyright-no-public-license"
            )
            expression["museum_practice_matrix"]["display_the_work"]["status"] = "separate_basis"

        self.mutate_registry(mutate)
        self.assertTrue(any(
            "practice posture drifted" in issue for issue in validate(self.root)
        ))

    def test_status_uncertainty_cannot_suppress_collection_documentation(self) -> None:
        def mutate(registry: dict) -> None:
            expression = next(
                item for item in registry["expressions"]
                if item["id"] == "rightsstatements-cne"
            )
            expression["museum_practice_matrix"]["publish_online"]["status"] = "separate_basis"

        self.mutate_registry(mutate)
        self.assertTrue(any(
            "blanket bar" in issue for issue in validate(self.root)
        ))

    def test_practical_readings_cannot_collapse_to_generic_copy(self) -> None:
        def mutate(registry: dict) -> None:
            first = registry["expressions"][0]["museum_practice_matrix"]
            first["publish_online"]["note"] = first["display_the_work"]["note"]

        self.mutate_registry(mutate)
        self.assertTrue(any(
            "specific rather than repeated" in issue for issue in validate(self.root)
        ))

    def test_public_copy_rejects_em_dashes(self) -> None:
        guide = self.root / "records/institutional-practice/rights-for-collectors.md"
        guide.write_text(
            guide.read_text(encoding="utf-8") + "\nAn em dash — here.\n",
            encoding="utf-8",
        )
        self.assertTrue(any("contains an em dash" in issue for issue in validate(self.root)))


if __name__ == "__main__":
    unittest.main()
