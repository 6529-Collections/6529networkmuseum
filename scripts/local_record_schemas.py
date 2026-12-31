"""The local schemas a record without a Museum envelope may declare.

``validate.py`` and ``bootstrap_validate.py`` both read this list. A record names its own schema in ``$schema``, so
without a closed list it could name a file that only holds shared definitions, and that file accepts any object.
Add a schema here in the same change that adds the first record without an envelope that uses it.
"""

from __future__ import annotations

from pathlib import Path


LOCAL_RECORD_SCHEMAS = frozenset({
    "about-classes.schema.json",
    "accession-media-presentation.schema.json",
    "accession-media-presentation-v2.schema.json",
    "accession-media-presentation-v3.schema.json",
    "accession-media-presentation-v4.schema.json",
    "accession-program.schema.json",
    "accession-register.schema.json",
    "approved-collections.schema.json",
    "essay-sections.schema.json",
    "governance-decisions.schema.json",
    "magnum-scholarship-machine-record.schema.json",
    "post-accession-diligence.schema.json",
    "program-media-manifest.schema.json",
    "program-media-presentation.schema.json",
    "program-outcome.schema.json",
    "program-outcome-index.schema.json",
    "proposed-acquisition.schema.json",
    "proposed-gift.schema.json",
    "proposed-gift-register.schema.json",
    "proposed-gift-wave-package.schema.json",
    "public-publication-bundle.schema.json",
    "record-summaries.schema.json",
    "wave-publication-public-safe-evidence.schema.json",
})


def is_local_record_schema(schema_path: Path, schemas_dir: Path) -> bool:
    """Say whether a resolved schema path is a listed local schema directly inside ``schemas_dir``."""
    return schema_path.parent == schemas_dir.resolve() and schema_path.name in LOCAL_RECORD_SCHEMAS
