#!/usr/bin/env python3
"""Validate the public rights handbook, registry, sources, and object links."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
REGISTRY_PATH = Path("docs/rights/registry.json")
SCHEMA_PATH = Path("schemas/rights-expression-registry.schema.json")
GUIDE_PATHS = (
    Path("records/institutional-practice/rights-and-licenses.md"),
    Path("records/institutional-practice/rights-for-artists.md"),
    Path("records/institutional-practice/rights-for-collectors.md"),
)
EXPECTED_CC = {
    "cc-by-4.0",
    "cc-by-sa-4.0",
    "cc-by-nd-4.0",
    "cc-by-nc-4.0",
    "cc-by-nc-sa-4.0",
    "cc-by-nc-nd-4.0",
}
# Each RightsStatements.org term and its URI, in the http form the vocabulary defines.
RIGHTS_STATEMENT_URIS = {
    f"rightsstatements-{code.lower()}": f"http://rightsstatements.org/vocab/{code}/1.0/"
    for code in ("InC", "InC-OW-EU", "InC-EDU", "InC-NC", "InC-RUU", "NoC-CR", "NoC-NC", "NoC-OKLR", "NoC-US", "CNE", "UND", "NKC")
}
EXPECTED_RIGHTS_STATEMENTS = set(RIGHTS_STATEMENT_URIS)
EXPECTED_CASEY_OBJECTS = {
    f"6529NM.2026.001.{index:02d}" for index in range(1, 8)
}
# The Works of the sixteen Keys and Gates places, CC0 since the Museum paid for
# them on 16 September 2026; each has its rights record under the program.
KEYS_AND_GATES_WORKS = {f"6529NM-W-{place + 7:04d}" for place in range(1, 17)}
# The name a rights record uses for each public license or dedication the
# registry can assign to an object.
LICENSE_NAMES = {
    "cc0-1.0": "CC0 1.0",
    "cc-by-4.0": "CC BY 4.0",
    "cc-by-sa-4.0": "CC BY-SA 4.0",
    "cc-by-nd-4.0": "CC BY-ND 4.0",
    "cc-by-nc-4.0": "CC BY-NC 4.0",
    "cc-by-nc-sa-4.0": "CC BY-NC-SA 4.0",
    "cc-by-nc-nd-4.0": "CC BY-NC-ND 4.0",
}
NEGATIONS = re.compile(r"\b(?:no|not|without|never|nor)\b", re.IGNORECASE)


def affirms(text: str, name: str) -> bool:
    """True when a sentence or clause of the text names the license and has no negation.

    "No CC BY 4.0 grant is documented" and "CC BY 4.0 is not granted" name a
    license only to deny it. The grants are checked separately; a granted use
    alone never establishes a public license.
    """
    for clause in re.split(r"(?<=[.;])\s+", text):
        if name in clause and not NEGATIONS.search(clause):
            return True
    return False


# Expressions an object assignment may use: each has a rule below that checks it
# against the rights record it is assigned to.
ASSIGNABLE_EXPRESSIONS = {*LICENSE_NAMES, "rightsstatements-inc", "custom-license"}
RIGHTS_ACTIONS = (
    "display_the_work",
    "publish_online",
    "publish_in_print",
    "make_preservation_copies",
    "share_an_adaptation",
    "make_commercial_use",
)
PRACTICE_STATUSES = {
    "ordinary",
    "ordinary_with_terms",
    "purpose_limited",
    "contextual",
    "separate_basis",
}


class DuplicateJsonKeyError(ValueError):
    pass


def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise DuplicateJsonKeyError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle, object_pairs_hook=reject_duplicate_keys)


def format_schema_error(error: Any) -> str:
    location = "/".join(str(part) for part in error.absolute_path) or "$"
    return f"{location}: {error.message}"


def validate(root: Path = ROOT) -> list[str]:
    issues: list[str] = []
    registry_path = root / REGISTRY_PATH
    schema_path = root / SCHEMA_PATH
    try:
        registry = load_json(registry_path)
        schema = load_json(schema_path)
    except (OSError, json.JSONDecodeError, DuplicateJsonKeyError) as exc:
        return [f"rights registry or schema is unreadable: {exc}"]

    schema_errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(registry),
        key=lambda error: list(error.absolute_path),
    )
    issues.extend(format_schema_error(error) for error in schema_errors)
    if schema_errors or not isinstance(registry, dict):
        return issues

    expressions = registry.get("expressions", [])
    if not isinstance(expressions, list) or not all(isinstance(item, dict) for item in expressions):
        return issues + ["expressions must be an array of objects"]
    ids = [item.get("id") for item in expressions]
    if len(ids) != len(set(ids)):
        issues.append("rights expression ids must be unique")
    by_id = {item.get("id"): item for item in expressions if isinstance(item.get("id"), str)}
    if {item_id for item_id, item in by_id.items() if item.get("group") == "creative_commons_license"} != EXPECTED_CC:
        issues.append("registry must contain exactly the six Creative Commons 4.0 licenses")
    if {item_id for item_id, item in by_id.items() if item.get("group") == "rights_statement"} != EXPECTED_RIGHTS_STATEMENTS:
        issues.append("registry must contain exactly the twelve RightsStatements.org 1.0 terms")
    for required_id in ("cc0-1.0", "public-domain-mark-1.0", "in-copyright-no-public-license", "custom-license"):
        if required_id not in by_id:
            issues.append(f"registry is missing required expression {required_id}")

    practice_notes: list[str] = []
    for expression_id, expression in by_id.items():
        matrix = expression.get("museum_practice_matrix")
        if not isinstance(matrix, dict):
            continue
        for action in RIGHTS_ACTIONS:
            reading = matrix.get(action)
            if not isinstance(reading, dict):
                continue
            status = reading.get("status")
            note = reading.get("note")
            if status not in PRACTICE_STATUSES:
                issues.append(f"{expression_id}: invalid Museum-practice status for {action}")
            if isinstance(note, str):
                practice_notes.append(note)
                if "—" in note:
                    issues.append(f"{expression_id}: Museum-practice note for {action} contains an em dash")
    if len(practice_notes) != 22 * len(RIGHTS_ACTIONS):
        issues.append("each rights expression must contain six Museum-practice readings")
    elif len(practice_notes) != len(set(practice_notes)):
        issues.append("Museum-practice readings must be specific rather than repeated generic copy")

    expected_practice_statuses = {
        "in-copyright-no-public-license": (
            "ordinary", "ordinary", "contextual", "ordinary", "separate_basis", "separate_basis"
        ),
        "cc0-1.0": ("ordinary",) * 6,
        "public-domain-mark-1.0": ("ordinary",) * 6,
        "cc-by-4.0": ("ordinary_with_terms",) * 6,
        "cc-by-sa-4.0": ("ordinary_with_terms",) * 6,
        "cc-by-nd-4.0": (
            "ordinary_with_terms", "ordinary_with_terms", "ordinary_with_terms",
            "ordinary_with_terms", "separate_basis", "ordinary_with_terms"
        ),
        "cc-by-nc-4.0": (
            "ordinary_with_terms", "ordinary_with_terms", "ordinary_with_terms",
            "ordinary_with_terms", "ordinary_with_terms", "separate_basis"
        ),
        "cc-by-nc-sa-4.0": (
            "ordinary_with_terms", "ordinary_with_terms", "ordinary_with_terms",
            "ordinary_with_terms", "ordinary_with_terms", "separate_basis"
        ),
        "cc-by-nc-nd-4.0": (
            "ordinary_with_terms", "ordinary_with_terms", "ordinary_with_terms",
            "ordinary_with_terms", "separate_basis", "separate_basis"
        ),
    }
    for expression_id, expected in expected_practice_statuses.items():
        expression = by_id.get(expression_id, {})
        matrix = expression.get("museum_practice_matrix", {})
        actual = tuple(
            matrix.get(action, {}).get("status")
            if isinstance(matrix.get(action), dict) else None
            for action in RIGHTS_ACTIONS
        ) if isinstance(matrix, dict) else ()
        if actual != expected:
            issues.append(f"{expression_id}: Museum-practice posture drifted from the reviewed model")

    # The Museum displays every work it holds (RIGHTS.md, "Display of the
    # collection"). Its reading of display and online presentation is never a
    # case-by-case review or a separate basis, whatever the license says about reuse.
    for expression_id, expression in by_id.items():
        matrix = expression.get("museum_practice_matrix", {})
        if not isinstance(matrix, dict):
            continue
        for action in ("display_the_work", "publish_online"):
            reading = matrix.get(action)
            if isinstance(reading, dict) and reading.get("status") not in {"ordinary", "ordinary_with_terms", "purpose_limited"}:
                issues.append(f"{expression_id}: the Museum displays every work it holds; {action} cannot be {reading.get('status')}")

    for expression_id in (
        "rightsstatements-inc",
        "rightsstatements-inc-ow-eu",
        "rightsstatements-inc-edu",
        "rightsstatements-inc-nc",
        "rightsstatements-inc-ruu",
        "rightsstatements-cne",
        "rightsstatements-und",
        "rightsstatements-nkc",
    ):
        matrix = by_id.get(expression_id, {}).get("museum_practice_matrix", {})
        if isinstance(matrix, dict) and any(
            isinstance(matrix.get(action), dict)
            and matrix[action].get("status") == "separate_basis"
            for action in ("display_the_work", "publish_online", "make_preservation_copies")
        ):
            issues.append(f"{expression_id}: status uncertainty cannot become a blanket bar on display, documentation, or preservation")

    declared_legal_paths: set[str] = set()
    for expression_id, expression in by_id.items():
        legal_code = expression.get("legal_code")
        needs_legal_code = expression.get("group") == "creative_commons_license" or expression_id == "cc0-1.0"
        if needs_legal_code != isinstance(legal_code, dict):
            issues.append(f"{expression_id}: legal-code presence does not match instrument type")
            continue
        if not isinstance(legal_code, dict):
            continue
        relative = legal_code.get("path")
        expected_hash = legal_code.get("sha256")
        if not isinstance(relative, str) or not isinstance(expected_hash, str):
            continue
        if relative in declared_legal_paths:
            issues.append(f"{expression_id}: legal text path is reused: {relative}")
        declared_legal_paths.add(relative)
        path = (root / relative).resolve()
        legal_root = (root / "docs/rights/legal-texts").resolve()
        if not path.is_relative_to(legal_root) or not path.is_file():
            issues.append(f"{expression_id}: legal text is missing or escapes its directory: {relative}")
            continue
        actual_hash = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
        if actual_hash != expected_hash:
            issues.append(f"{expression_id}: legal text digest mismatch; expected {expected_hash}, got {actual_hash}")
        source_uri = legal_code.get("source_uri", "")
        pinned_commit = registry.get("sources", {}).get("creative_commons_data_commit", "")
        if f"/{pinned_commit}/" not in source_uri:
            issues.append(f"{expression_id}: legal source URI is not pinned to the declared Creative Commons commit")

    legal_dir = root / "docs/rights/legal-texts"
    actual_legal_paths = {
        path.relative_to(root).as_posix() for path in legal_dir.glob("*.txt")
    } if legal_dir.is_dir() else set()
    if actual_legal_paths != declared_legal_paths:
        issues.append(
            "legal text inventory differs from registry: "
            f"declared {sorted(declared_legal_paths)}, found {sorted(actual_legal_paths)}"
        )

    # RightsStatements.org defines each statement's URI with the http scheme,
    # http://rightsstatements.org/vocab/<code>/1.0/, and IIIF and the profile's
    # vocabulary policy take that form.
    for expression_id in sorted(EXPECTED_RIGHTS_STATEMENTS & set(by_id)):
        uri = by_id[expression_id].get("canonical_uri")
        if uri != RIGHTS_STATEMENT_URIS[expression_id]:
            issues.append(f"{expression_id}: canonical_uri must be the http RightsStatements.org URI {RIGHTS_STATEMENT_URIS[expression_id]}, got {uri!r}")

    # Every rights record of an accessioned object has exactly one assignment, so
    # each rights statement carries the URI of its term where the term has one.
    assignments = registry.get("object_assignments", [])
    assignment_ids = [item.get("object_id") for item in assignments if isinstance(item, dict)]
    if len(assignment_ids) != len(set(assignment_ids)):
        issues.append("object assignments must name each object once")
    if not EXPECTED_CASEY_OBJECTS <= set(assignment_ids):
        issues.append("object assignments must cover each Casey accession object exactly once")
    rights_paths = {
        path.relative_to(root).as_posix()
        for folder in ("accessions", "programs", "proposed-gifts")
        for path in (root / "records" / folder).glob("*/rights/*.json")
    }
    assigned_paths = {item.get("rights_record_path") for item in assignments if isinstance(item, dict)}
    for missing in sorted(rights_paths - assigned_paths):
        issues.append(f"{missing}: rights record has no object assignment")
    for assignment in assignments:
        if not isinstance(assignment, dict):
            continue
        object_id = assignment.get("object_id")
        expression_id = assignment.get("expression_id")
        rights_path_value = assignment.get("rights_record_path")
        if expression_id not in by_id:
            issues.append(f"{object_id}: unknown rights expression {expression_id!r}")
        elif expression_id not in ASSIGNABLE_EXPRESSIONS:
            issues.append(f"{object_id}: rights expression {expression_id!r} has no rule that checks it against a rights record")
        if object_id in EXPECTED_CASEY_OBJECTS and expression_id != "cc-by-nc-4.0":
            issues.append(f"{object_id}: Casey rights assignment must match reviewed CC BY-NC 4.0 record")
        if object_id in KEYS_AND_GATES_WORKS and expression_id != "cc0-1.0":
            issues.append(f"{object_id}: Keys and Gates works are assigned CC0 1.0")
        if not isinstance(rights_path_value, str):
            continue
        rights_path = (root / rights_path_value).resolve()
        allowed_roots = [(root / "records" / folder).resolve() for folder in ("accessions", "programs", "proposed-gifts")]
        if not any(rights_path.is_relative_to(allowed) for allowed in allowed_roots) or not rights_path.is_file():
            issues.append(f"{object_id}: rights record is missing or escapes records/: {rights_path_value}")
            continue
        try:
            rights_record = load_json(rights_path)
        except (OSError, json.JSONDecodeError, DuplicateJsonKeyError) as exc:
            issues.append(f"{object_id}: rights record is unreadable: {exc}")
            continue
        payload = rights_record.get("payload", {}) if isinstance(rights_record, dict) else {}
        if payload.get("object_id") != object_id:
            issues.append(f"{object_id}: rights record object_id does not match assignment")
        rights_text = " ".join(
            str(payload.get(key, "")) for key in ("basis", "rights_holder_reference")
        )
        grants = payload.get("grants") if isinstance(payload.get("grants"), dict) else {}
        derivative = grants.get("derivative_use") if isinstance(grants.get("derivative_use"), dict) else {}
        statuses = {
            grant.get("grant_status") for grant in grants.values() if isinstance(grant, dict)
        }
        named_license = LICENSE_NAMES.get(expression_id)
        if named_license is not None and not affirms(rights_text, named_license):
            issues.append(f"{object_id}: rights record does not state assigned {named_license} basis")
        # A public license is affirmed by the grants, not by a name the text may only deny.
        if expression_id == "cc0-1.0" and statuses != {"granted"}:
            issues.append(f"{object_id}: CC0 1.0 assignment requires every grant in its rights record to be granted")
        if named_license is not None and expression_id != "cc0-1.0" and not statuses & {"granted", "granted_with_conditions"}:
            issues.append(f"{object_id}: {named_license} assignment requires a granted use in its rights record")
        if expression_id == "rightsstatements-inc":
            # In Copyright: no derivative use is granted, and not every use is granted as a public license would.
            affirmed = [name for name in LICENSE_NAMES.values() if affirms(rights_text, name)]
            if affirmed or derivative.get("grant_status") == "granted" or statuses == {"granted"}:
                issues.append(f"{object_id}: In Copyright assignment contradicts a public license or derivative grant in its rights record")
        if expression_id == "custom-license" and "License" not in rights_text and "licence" not in rights_text:
            issues.append(f"{object_id}: custom-license assignment requires its rights record to name the license")

    program_notes = registry.get("program_notes", [])
    if len(program_notes) != 1 or program_notes[0].get("program_id") != "6529NM-AP-01":
        issues.append("registry must retain one Keys and Gates program-level rights note")
    else:
        # Selection and the payments of 16 September 2026 met the condition of each
        # artist's CC0 declaration; the note and the sixteen assignments must agree.
        cc0_works = {
            item.get("object_id")
            for item in assignments
            if isinstance(item, dict) and item.get("expression_id") == "cc0-1.0" and item.get("object_id") in KEYS_AND_GATES_WORKS
        }
        if program_notes[0].get("effective_status") != "effective" or program_notes[0].get("expression_id") != "cc0-1.0":
            issues.append("Keys and Gates CC0 is effective for the sixteen paid places; the program note must say so")
        if cc0_works != KEYS_AND_GATES_WORKS:
            issues.append("each of the sixteen Keys and Gates works must be assigned CC0 1.0")

    expected_titles = (
        "# Rights in digital art",
        "# Rights for artists",
        "# Rights for collectors",
    )
    for relative, expected_title in zip(GUIDE_PATHS, expected_titles, strict=True):
        path = root / relative
        if not path.is_file():
            issues.append(f"missing public guide: {relative.as_posix()}")
            continue
        text = path.read_text(encoding="utf-8")
        if not text.startswith(expected_title + "\n"):
            issues.append(f"{relative.as_posix()}: expected title {expected_title!r}")
        if "—" in text:
            issues.append(f"{relative.as_posix()}: public guide contains an em dash")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    issues = validate(args.root.resolve())
    if issues:
        print("Rights handbook validation failed:")
        print("\n".join(f"- {issue}" for issue in issues))
        return 1
    links = len(load_json(args.root.resolve() / REGISTRY_PATH).get("object_assignments", []))
    print(f"Rights handbook validation passed: 22 expressions, 7 legal texts, {links} object links, and 3 public guides are consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
