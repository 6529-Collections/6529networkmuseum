"""Artist authority data for The Assembly Collection, lot 6529NM.2026.007.

Each artist batch keeps its data in its own module, ``bNN.py``, so that the
parallel batches never edit the same lines. A module defines ``BATCH``:

``batch``
    The batch label, for example ``"B04"``.
``constructor_id`` and ``constructed_at``
    The constructor of every record the batch creates or amends.
``lot``
    The accession lot the artists' works belong to. New records cite it as
    their source record.
``artists``
    New artists. Each entry yields one ``AGENT`` and one ``ARTIST`` record:
    ``key`` (the public slug; the identity inventory binds
    ``<lot>:artist:<key>`` to the two IDs), ``name``, ``agent_id``,
    ``artist_id``, ``agent_kind``, ``authority_status``, ``study`` (the
    repository path of the artist-practice study), ``study_title`` (optional;
    without it the study is cited by its own title line), ``summary``, ``areas``,
    ``role_contexts``, ``authority_sources`` and ``practice_sources``
    (evidence specifications, see below), ``holdings`` (public-collection
    holdings in the format of ``docs/public-entity-ontology.md``, added to the
    practice evidence) and ``name_variants`` (each with ``value``,
    ``variant_role``, ``source_kind`` and ``sources``).
``amendments``
    Extensions of records already on main, keyed by entity ID: a new
    ``record_version``, evidence to add (``authority_sources``, and for an
    ARTIST a ``study``, ``study_title``, ``summary``, ``areas`` and
    ``practice_sources``),
    and optionally ``authority_status``, ``add_role_contexts``,
    ``add_name_variants`` and ``add_source_record_ids``. The amended record
    takes the batch's constructor and construction time.

An evidence specification is ``{"label", "uri", "observed_at", "class"}``,
with an optional ``notes``, where ``uri`` is an HTTPS, IPFS or Arweave locator
or a repository path.

``load_batches`` returns every batch in module order. The generator in
``migrate_public_entities.py`` turns them into records.
"""

from __future__ import annotations

import importlib
import pkgutil
import re
from typing import Any

BATCH_MODULE = re.compile(r"b\d{2}")


def load_batches() -> list[dict[str, Any]]:
    batches: list[dict[str, Any]] = []
    for module in sorted(pkgutil.iter_modules(__path__), key=lambda item: item.name):
        if not BATCH_MODULE.fullmatch(module.name):
            continue
        batch = importlib.import_module(f"{__name__}.{module.name}").BATCH
        if not isinstance(batch, dict) or batch.get("batch", "").lower() != module.name:
            raise ValueError(f"assembly artist module {module.name} must define BATCH for batch {module.name.upper()}")
        batches.append(batch)
    return batches
