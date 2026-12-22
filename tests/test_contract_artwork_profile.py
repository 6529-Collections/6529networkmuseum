"""Proposed Museum profile. Exercise schema fragments without registering a namespace."""

import json
import unittest
from copy import deepcopy
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "eip155:1/nmwork1:"
WORKS = (
    "0x" + "a" * 40,  # Synthetic schedule entry
    "0x8e428672f169be2245c82d07ecfd312fcec40041",
    "0x" + "c" * 40,  # Synthetic schedule entry
)
ZERO = "0x" + "0" * 40
DIGEST = {"type": "string", "pattern": "^sha256:[a-f0-9]{64}$"}
ADDRESS = {"type": "string", "pattern": "^0x[a-f0-9]{40}$", "not": {"const": ZERO}}


def branches(stage):
    """Keep the existing fragment intact. Model the second branch only in tests."""
    schema = json.loads((ROOT / "schemas" / f"{stage}.schema.json").read_text())
    defs = schema["$defs"]
    if stage == "object-record":
        original = schema["allOf"][1]["properties"]["chain_identity"]
    else:
        original = defs["object" if stage == "proposed-gift" else "asset"]
    draft = deepcopy(original)
    props = draft["properties"]
    required = draft["required"]
    remove = ["token_id", "caip19"]
    add = {
        "token_standard": {"const": "legacy_evm"},
        "chain_id": {"const": 1 if stage == "object-record" else "eip155:1"},
        "contract": ADDRESS,
        "asset_key": {"type": "string", "pattern": "^eip155:1/nmwork1:0x[a-f0-9]{40}$"},
        "control_report_sha256": DIGEST,
    }
    if stage == "proposed-gift":
        # Keep the work, artist, rights and proposal identifiers. Replace the
        # photographic fields and token evidence with fixed reports.
        remove += ["location", "country", "archive_number", "edition", "curation",
                   "metadata", "image", "chain_observation", "provenance"]
        for field in ("provenance", "rendering", "finalized_owner_observation"):
            add[field + "_sha256"] = DIGEST
    elif stage == "gift-acceptance-authorization":
        add["custody_receipt_transaction"] = {"type": "string", "pattern": "^0x[a-f0-9]{64}$"}
    else:
        props["custody_account"] = {"type": "string", "pattern": "^eip155:1:0x[a-fA-F0-9]{40}$"}
    for field in remove:
        del props[field]
        required.remove(field)
    props.update(add)
    required.extend(k for k in add if k not in required)
    result = {"$defs": defs, "oneOf": [original, draft]}
    Draft202012Validator.check_schema(result)
    return Draft202012Validator(result)


def schedule_keys(rows):
    seen = set()
    for row in rows:
        key = row["asset_key"]
        if key != PREFIX + row["contract"] or key in seen:
            raise ValueError("Conflicting or duplicate contract artwork")
        seen.add(key)
    return seen


class ContractArtworkTest(unittest.TestCase):
    def setUp(self):
        self.auth = branches("gift-acceptance-authorization")
        self.work = branches("object-record")
        self.gift = branches("proposed-gift")
        self.identity = dict(contract=WORKS[0], asset_key=PREFIX + WORKS[0],
                             chain_id="eip155:1", token_standard="legacy_evm",
                             control_report_sha256="sha256:" + "a" * 64)
        self.tx = "0x" + "b" * 64
        self.row = dict(self.identity, object_id="6529NM.2099.001.1", title="Fixture",
                        custody_receipt_log=0, custody_receipt_transaction=self.tx)

    def test_three_addresses_and_one_schedule(self):
        rows = [dict(self.row, contract=a, asset_key=PREFIX + a,
                     object_id=f"6529NM.2099.001.{i}", custody_receipt_log=i)
                for i, a in enumerate(WORKS, 1)]
        for row in rows:
            self.auth.validate(row)
        self.assertEqual(len(schedule_keys(rows)), 3)
        for bad in [rows + rows[:1], [dict(self.row, contract=WORKS[1])]]:
            with self.assertRaises(ValueError):
                schedule_keys(bad)

    def test_no_sentinel_or_mixed_identity(self):
        for change in [dict(token_id=x) for x in (None, "", "0", "1")] + [
            dict(caip19=PREFIX + WORKS[0]), dict(chain_id="eip155:10"),
            dict(contract=ZERO, asset_key=PREFIX + ZERO), dict(contract=WORKS[0].upper()),
            dict(asset_key=PREFIX + WORKS[0] + "/0"), dict(token_standard="ERC-721"),
        ]:
            self.assertFalse(self.auth.is_valid(dict(self.row, **change)), change)
        for key in self.row:
            self.assertFalse(self.auth.is_valid({k:v for k,v in self.row.items() if k != key}))

    def test_object_keeps_custody_checks_and_existing_tokens(self):
        common = dict(acquisition_transaction=self.tx, custody_receipt_transaction=self.tx,
                      custody_receipt_block=1, custody_receipt_log=0,
                      custody_account="eip155:1:0x" + "1"*40, custody_status="verified",
                      custody_verified_at="2099-01-01T00:00:00Z", custody_block=2)
        work = dict(self.identity, **common, chain_id=1)
        self.work.validate(work)
        self.assertFalse(self.work.is_valid(dict(work, custody_account="eip155:2:0x" + "1"*40)))
        for key in common:
            self.assertFalse(self.work.is_valid({k:v for k,v in work.items() if k != key}))
        for standard in ["ERC-721", "ERC-1155"]:
            resource = standard.lower().replace("-", "")
            token = dict(common, contract=WORKS[0], chain_id=1, token_standard=standard,
                         caip19=f"eip155:1/{resource}:{WORKS[0]}/0", token_id="0")
            self.work.validate(token)
            del token["token_id"]
            self.assertFalse(self.work.is_valid(token))

    def test_proposal_requires_independent_reports(self):
        digest = "sha256:" + "f"*64
        gift = dict(self.identity, candidate_object_id="6529NM-PG-2099-001.OBJ-001",
                    title="Fixture", artist="Example", date=2026, provenance_sha256=digest,
                    rendering_sha256=digest, finalized_owner_observation_sha256=digest,
                    rights=dict(copyright_notice="Example", license="Example",
                                copyright_holder="Example",
                                token_transfer_rights_effect="no_copyright_or_reproduction_grant_asserted"))
        self.gift.validate(gift)
        for field in [k for k in gift if k.endswith("_sha256")]:
            self.assertFalse(self.gift.is_valid({k:v for k,v in gift.items() if k != field}))

def matches_receipt(row, evidence, sender, safe):
    """Compare decoded fixture fields. A reviewer must authenticate the evidence."""
    schedule_keys([row])
    expected = {
        "chain_id": row["chain_id"],
        "transaction": row["custody_receipt_transaction"],
        "log_index": row["custody_receipt_log"],
        "emitter": row["contract"],
        "event": "OwnershipTransferred(address,address)",
        "call": ("transferOwnership(address)", sender, row["contract"], safe),
        "value_wei": 0,
        "sale_completed_by_work": False,
        "previous_owner": sender,
        "recipient": safe,
        "owner_before": sender,
        "owner_at_receipt": safe,
        "owner_at_review": safe,
        "finalized": True,
        "success": True,
        "listed": False,
    }
    return sender != safe and all(
        type(evidence.get(k)) is type(v) and evidence[k] == v for k, v in expected.items()
    )


class ReceiptTest(unittest.TestCase):
    def test_decoded_event_and_owner_reads_must_agree(self):
        sender, safe = ("0x" + digit * 40 for digit in "12")
        tx = "0x" + "3" * 64
        row = dict(chain_id="eip155:1", asset_key=PREFIX + WORKS[1], contract=WORKS[1],
                   custody_receipt_transaction=tx, custody_receipt_log=4)
        receipt = dict(chain_id="eip155:1", transaction=tx, log_index=4, emitter=WORKS[1],
                       event="OwnershipTransferred(address,address)", previous_owner=sender,
                       call=("transferOwnership(address)", sender, WORKS[1], safe),
                       value_wei=0, sale_completed_by_work=False,
                       recipient=safe, owner_before=sender, owner_at_receipt=safe,
                       owner_at_review=safe, finalized=True, success=True, listed=False)
        self.assertTrue(matches_receipt(row, receipt, sender, safe))
        for k in receipt:
            incomplete = {field: value for field, value in receipt.items() if field != k}
            self.assertFalse(matches_receipt(row, incomplete, sender, safe), k)
        for error in [dict(sale_completed_by_work=True), dict(value_wei=1),
                      dict(call=("buyNow()", safe, WORKS[1])),
                      dict(call=("transferOwnership(address)", sender, WORKS[2], safe)),
                      dict(emitter=WORKS[2]), dict(event="Transfer(address,address,uint256)"),
                      dict(log_index=5), dict(owner_at_review=sender), dict(listed=True),
                      dict(finalized=False), dict(success=False), dict(recipient=sender)]:
            self.assertFalse(matches_receipt(row, dict(receipt, **error), sender, safe))
