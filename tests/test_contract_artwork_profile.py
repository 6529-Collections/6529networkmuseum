"""Proposed Museum profile. Exercise schema fragments without registering a namespace."""

import json
import unittest
from copy import deepcopy
from pathlib import Path

from Crypto.Hash import keccak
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


# Raw mainnet receipts retained as fixtures. Each file holds the
# eth_getTransactionReceipt and eth_getTransactionByHash responses unchanged.
RAW_RECEIPTS = ROOT / "tests" / "fixtures" / "contract-artwork-receipts"
DELEGATION_MANAGER = "0xdb9b1e94b5b69df7e401ddbede43491141047db3"


def keccak256(text):
    digest = keccak.new(digest_bits=256)
    digest.update(text.encode("ascii"))
    return "0x" + digest.hexdigest()


# Event topics and selectors derived from the verified Face signatures.
TOPIC_OWNERSHIP = keccak256("OwnershipTransferred(address,address)")
TOPIC_SALE = keccak256("SaleCompleted(uint256,address,address)")
SELECTOR_TRANSFER = keccak256("transferOwnership(address)")[:10]
SELECTOR_BUY = keccak256("buyNow()")[:10]
SELECTOR_REDEEM = keccak256("redeemDelegations(bytes[],bytes32[],bytes[])")[:10]


def topic_address(topic):
    return "0x" + topic[-40:].lower()


def inner_calls(calldata, face, selector, zero_value=True):
    """Locate <face><value><selector><argument> tuples inside wrapper calldata.

    This is a byte-pattern search of the DelegationManager execution tuples
    (target, value, callData), not a full ABI decode of the wrapper. A
    transferOwnership tuple must carry zero value. A buyNow tuple carries the
    price as its value and takes no argument.
    """
    data, needle, hits = calldata[2:].lower(), face[2:].lower(), []
    position = 0
    while (found := data.find(needle, position)) >= 0:
        rest = data[found + 40:]
        value_ok = len(rest) >= 72 and (not zero_value or int(rest[:64], 16) == 0)
        if value_ok and "0x" + rest[64:72] == selector:
            hits.append({"value_wei": int(rest[:64], 16),
                         "argument": "0x" + rest[96:136] if len(rest) >= 136 else None})
        position = found + 2
    return hits


def read_raw_receipt(bundle, face):
    """Decode the raw logs and calldata. Derive the sale flag from the logs."""
    receipt, tx, face = bundle["receipt"], bundle["tx"], face.lower()
    work_logs = [log for log in receipt["logs"] if log["address"].lower() == face]
    ownership = [log for log in work_logs if log["topics"][0] == TOPIC_OWNERSHIP]
    sales = [log for log in work_logs if log["topics"][0] == TOPIC_SALE]
    outer_to = (tx["to"] or "").lower()
    direct = outer_to == face and tx["input"][:10] == SELECTOR_TRANSFER
    inner = [] if direct else inner_calls(tx["input"], face, SELECTOR_TRANSFER)
    inner_buys = [] if direct else inner_calls(tx["input"], face, SELECTOR_BUY, zero_value=False)
    reasons = []
    if receipt["status"] != "0x1" or receipt["transactionHash"] != tx["hash"]:
        reasons.append("failed transaction or mismatched receipt")
    if len(ownership) != 1:
        reasons.append(f"expected one OwnershipTransferred from the work, found {len(ownership)}")
    if sales:
        reasons.append("SaleCompleted emitted by the work at log "
                       + ", ".join(str(int(log["logIndex"], 16)) for log in sales))
    if int(tx["value"], 16) != 0 and outer_to == face:
        reasons.append("transaction sent ETH to the work")
    if not direct and not inner:
        reasons.append("call path to transferOwnership not established")
    previous = topic_address(ownership[0]["topics"][1]) if ownership else None
    recipient = topic_address(ownership[0]["topics"][2]) if ownership else None
    if direct and ownership:
        if tx["from"].lower() != previous:
            reasons.append("direct caller is not the previous owner")
        if "0x" + tx["input"][34:74] != recipient:
            reasons.append("transferOwnership argument differs from event recipient")
    if inner and inner[0]["argument"] != recipient:
        reasons.append("inner transferOwnership argument differs from event recipient")
    return {
        "transaction": receipt["transactionHash"],
        "ownership_logs": [int(log["logIndex"], 16) for log in ownership],
        "sale_logs": [int(log["logIndex"], 16) for log in sales],
        "previous_owner": previous,
        "recipient": recipient,
        "call_path": "direct" if direct else "inner" if inner else "none",
        "inner_buy_now": inner_buys,
        "direct_buy_now": outer_to == face and tx["input"][:10] == SELECTOR_BUY,
        "reasons": reasons,
    }


def raw_evidence(bundle, face, decoded, sale_flag):
    """Build the fields matches_receipt compares from the decoded raw receipt."""
    receipt, tx = bundle["receipt"], bundle["tx"]
    if decoded["call_path"] == "direct":
        call = ("transferOwnership(address)", tx["from"].lower(), face, "0x" + tx["input"][34:74])
    elif decoded["call_path"] == "inner":
        call = ("transferOwnership(address)", decoded["previous_owner"], face,
                inner_calls(tx["input"], face, SELECTOR_TRANSFER)[0]["argument"])
    elif decoded["direct_buy_now"]:
        call = ("buyNow()", tx["from"].lower(), face)
    else:
        call = (tx["input"][:10], tx["from"].lower(), (tx["to"] or "").lower())
    return dict(chain_id="eip155:1", transaction=receipt["transactionHash"],
                log_index=decoded["ownership_logs"][0], emitter=face,
                event="OwnershipTransferred(address,address)", call=call,
                value_wei=int(tx["value"], 16) if (tx["to"] or "").lower() == face else 0,
                sale_completed_by_work=sale_flag,
                previous_owner=decoded["previous_owner"], recipient=decoded["recipient"],
                owner_before=decoded["previous_owner"], owner_at_receipt=decoded["recipient"],
                owner_at_review=decoded["recipient"], finalized=True, success=True, listed=False)


class RawReceiptTest(unittest.TestCase):
    CASES = {
        "sale_0041": ("face-0041-sale-0x60cdc00c.json",
                      "0x8e428672f169be2245c82d07ecfd312fcec40041"),
        "direct": ("direct-transfer-0xbba9a230.json",
                   "0xbac5f03192020af619fb53cf78943319f970c87d"),
        "batched_439": ("face-439-batched-transfer-0x4c505d49.json",
                        "0x259a180dc24d2d48e66994bf6f34af22e0285f7a"),
        "delegated_sale": ("delegated-buynow-sale-0x8980fccb.json",
                           "0xdab71595d18d5437589d8af7774495e0cfecdaf2"),
    }

    def load(self, case):
        name, face = self.CASES[case]
        return json.loads((RAW_RECEIPTS / name).read_text()), face

    def compare(self, bundle, face, decoded, sale_flag):
        row = dict(chain_id="eip155:1", asset_key=PREFIX + face, contract=face,
                   custody_receipt_transaction=decoded["transaction"],
                   custody_receipt_log=decoded["ownership_logs"][0])
        evidence = raw_evidence(bundle, face, decoded, sale_flag)
        return matches_receipt(row, evidence, decoded["previous_owner"], decoded["recipient"])

    def test_event_topics_match_the_retained_logs(self):
        self.assertEqual(TOPIC_OWNERSHIP,
                         "0x8be0079c531659141344cd1fd0a4f28419497f9722a3daafe3b4186f6b6457e0")
        self.assertEqual(TOPIC_SALE,
                         "0xdb87be53c711a1eb193f5fffddcfd85425990853a8423fa2bfd4a8620c218ed4")
        self.assertEqual(SELECTOR_TRANSFER, "0xf2fde38b")
        self.assertEqual(SELECTOR_BUY, "0x9c3962f0")

    def test_real_0041_sale_is_rejected_from_its_logs(self):
        bundle, face = self.load("sale_0041")
        decoded = read_raw_receipt(bundle, face)
        self.assertEqual(decoded["transaction"],
                         "0x60cdc00c10fcff6114047d79862dd01fb9c8b0e0d760cbfbfe912bb508642375")
        self.assertEqual(decoded["sale_logs"], [187])
        self.assertEqual(decoded["ownership_logs"], [188])
        self.assertTrue(decoded["direct_buy_now"])
        self.assertEqual(decoded["call_path"], "none")
        self.assertEqual(int(bundle["tx"]["value"], 16), 80000000000000000)
        self.assertTrue(any("SaleCompleted" in reason and "187" in reason
                            for reason in decoded["reasons"]))
        self.assertTrue(decoded["reasons"])
        # The unchanged comparison rejects the sale when given the real buyNow call.
        self.assertFalse(self.compare(bundle, face, decoded, sale_flag=True))
        self.assertFalse(self.compare(bundle, face, decoded, sale_flag=False))

    def test_assumed_transfer_call_would_hide_the_sale(self):
        # A reviewer who reads only log 188 and assumes transferOwnership would
        # accept the sale. Deriving the flag from log 187 still rejects it.
        for case in ("sale_0041", "delegated_sale"):
            bundle, face = self.load(case)
            decoded = read_raw_receipt(bundle, face)
            assumed = dict(decoded, call_path="direct")
            bundle = deepcopy(bundle)
            bundle["tx"]["input"] = SELECTOR_TRANSFER + "0" * 24 + decoded["recipient"][2:]
            bundle["tx"]["from"] = decoded["previous_owner"]
            bundle["tx"]["to"] = face
            bundle["tx"]["value"] = "0x0"
            self.assertTrue(self.compare(bundle, face, assumed, sale_flag=False), case)
            self.assertFalse(self.compare(bundle, face, assumed, sale_flag=bool(decoded["sale_logs"])), case)
            self.assertTrue(decoded["reasons"], case)

    def test_direct_transfer_is_accepted(self):
        bundle, face = self.load("direct")
        decoded = read_raw_receipt(bundle, face)
        self.assertEqual(decoded["transaction"],
                         "0xbba9a23007a2b45073c4fc7761a9951769528e27524d462695cfa59cbcbc4ad7")
        self.assertEqual(decoded["ownership_logs"], [149])
        self.assertEqual(decoded["sale_logs"], [])
        self.assertEqual(decoded["call_path"], "direct")
        self.assertEqual(decoded["reasons"], [])
        self.assertTrue(self.compare(bundle, face, decoded, sale_flag=bool(decoded["sale_logs"])))

    def test_face_439_batched_transfer_into_safe_is_accepted(self):
        bundle, face = self.load("batched_439")
        decoded = read_raw_receipt(bundle, face)
        self.assertEqual(decoded["transaction"],
                         "0x4c505d49d376c832a8d87197d90192b360fd1d52cc5643771942f2514ad01782")
        self.assertEqual(bundle["tx"]["to"].lower(), DELEGATION_MANAGER)
        self.assertEqual(bundle["tx"]["input"][:10], SELECTOR_REDEEM)
        self.assertEqual(decoded["ownership_logs"], [33])
        self.assertEqual(decoded["sale_logs"], [])
        self.assertEqual(decoded["call_path"], "inner")
        self.assertEqual(decoded["recipient"], "0x5078d1e25a84a3aa133c9c5de5c46c84384ddd93")
        self.assertEqual(decoded["reasons"], [])
        self.assertTrue(self.compare(bundle, face, decoded, sale_flag=bool(decoded["sale_logs"])))

    def test_delegated_buy_now_sale_is_rejected(self):
        bundle, face = self.load("delegated_sale")
        decoded = read_raw_receipt(bundle, face)
        self.assertEqual(decoded["transaction"],
                         "0x8980fccbb738b5795117367766cc13f21e8cf7552ec97c9c36385d881510a9bc")
        self.assertEqual(bundle["tx"]["to"].lower(), DELEGATION_MANAGER)
        self.assertEqual(decoded["sale_logs"], [191])
        self.assertEqual(decoded["ownership_logs"], [192])
        self.assertEqual(decoded["inner_buy_now"],
                         [{"value_wei": 150000000000000000, "argument": None}])
        self.assertEqual(decoded["call_path"], "none")
        self.assertTrue(decoded["reasons"])
        self.assertFalse(self.compare(bundle, face, decoded, sale_flag=True))
