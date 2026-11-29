#!/usr/bin/env python3
"""Verify and retain the donor's signed Deed of Gift of 29 November 2026.

punk6529 signed one Deed of Gift, personally and as authorized signatory of
6529 Holdings LLC and its subsidiaries, from the address that delivered the
gifts.  It covers lots 6529NM.2026.001, .002, .003, .005 and .007.

The tool takes the exact signed message bytes and the EIP-191 signature,
computes the EIP-191 digest, and recovers the signer through Ethereum's
``ecrecover`` precompile with ``eth_call`` at a finalized block, keeping the
JSON-RPC responses byte for byte.  It writes the message, a verification
summary and a manifest to ``evidence/deed-of-gift-2026-11-29``.  It proves
which address signed which bytes; the legal effect of the deed is recorded in
each lot's accession certificate.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import shutil
import sys

import acquire_assembly_collection_evidence as acq
from validate import keccak256


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "evidence" / "deed-of-gift-2026-11-29"
MESSAGE_NAME = "deed-of-gift-signed-message.txt"
SIGNER = "0x6daa633c23615a29471deafae351727867e7dad1"
SIGNATURE = (
    "0x3fea64391edf248167dfcef070ba9cec302b096b5954e678d1db2371013f919e"
    "5a760d540de1153a937b7be50f1c4f151d12a4c781e65a7ff09e64de8802695a1c"
)
MESSAGE_SHA256 = "sha256:0f65a5914ab1bbf19fdc4a355bcbb7e45d14fe3b9309dd0b34aec2617c435038"
ETHERSCAN_PUBLICATION = "https://etherscan.io/verifySig/343925"
ECRECOVER = "0x0000000000000000000000000000000000000001"
LOTS = ["6529NM.2026.001", "6529NM.2026.002", "6529NM.2026.003", "6529NM.2026.005", "6529NM.2026.007"]


def eip191_digest(message: bytes) -> bytes:
    prefix = b"\x19Ethereum Signed Message:\n" + str(len(message)).encode("ascii")
    return keccak256(prefix + message)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message", type=Path, help="file holding the exact signed message bytes")
    parser.add_argument("--cast-result", required=True, help="the output line of `cast wallet verify` for the same bytes and signature")
    parser.add_argument("--cast-version", required=True)
    args = parser.parse_args()

    message = args.message.read_bytes()
    if "sha256:" + hashlib.sha256(message).hexdigest() != MESSAGE_SHA256:
        print("Deed of Gift verification refused: the message bytes differ from the signed message")
        return 1
    signature = bytes.fromhex(SIGNATURE[2:])
    if len(signature) != 65:
        print("Deed of Gift verification refused: the signature is not 65 bytes")
        return 1
    r, s, v = signature[:32], signature[32:64], signature[64]
    if v < 27:
        v += 27
    digest = eip191_digest(message)

    try:
        acq.prepare_output(OUTPUT)
        store = acq.RawStore(OUTPUT)
        request, response, result, transport = acq.rpc("eth_chainId", [])
        if result != "0x1":
            raise acq.EvidenceError(f"RPC is not Ethereum mainnet: {result!r}")
        store.keep("chain", request, response, transport)
        request, response, finalized, transport = acq.rpc("eth_getBlockByNumber", ["finalized", False])
        if not isinstance(finalized, dict):
            raise acq.EvidenceError("finalized tag did not return a block")
        store.keep("finalized-block", request, response, transport)
        selector = {"blockHash": finalized["hash"], "requireCanonical": True}
        data = "0x" + digest.hex() + f"{v:064x}" + r.hex() + s.hex()
        request, response, result, transport = acq.rpc("eth_call", [{"to": ECRECOVER, "data": data}, selector])
        recovered = acq.address_word(result)
        store.keep("ecrecover", request, response, transport)
        if recovered != SIGNER:
            raise acq.EvidenceError(f"ecrecover returned {recovered}, not the donor address")
    except (acq.EvidenceError, OSError, ValueError, KeyError) as exc:
        print(f"Deed of Gift verification refused: {exc}")
        return 1

    shutil.copyfile(args.message, OUTPUT / MESSAGE_NAME)
    summary = {
        "record_type": "DEED_OF_GIFT_SIGNATURE_VERIFICATION",
        "record_id": "6529NM-DEED-2026-11-29-01",
        "instrument": "Deed of Gift by punk6529, personally and as authorized signatory of 6529 Holdings LLC and its subsidiaries",
        "dated": "2026-11-29",
        "lots": LOTS,
        "title_instrument_ids": {lot: f"{lot}.TITLE-01" for lot in LOTS},
        "message": {
            "path": MESSAGE_NAME,
            "sha256": MESSAGE_SHA256,
            "size": len(message),
            "encoding": "UTF-8, LF line endings, no trailing newline; these are the exact signed bytes",
        },
        "signature_scheme": "EIP-191 personal_sign",
        "signature": SIGNATURE,
        "signature_parts": {"r": "0x" + r.hex(), "s": "0x" + s.hex(), "v": v},
        "eip191_digest": "0x" + digest.hex(),
        "signer_address": SIGNER,
        "signer_is_delivery_address": True,
        "verifications": [
            {
                "method": "Ethereum ecrecover precompile (address 0x01) through eth_call at a finalized block hash",
                "endpoint": acq.RPC_URL,
                "finalized_block": {
                    "number": int(finalized["number"], 16),
                    "hash": finalized["hash"],
                    "timestamp": acq.iso_from_hex_seconds(finalized["timestamp"]),
                },
                "recovered_address": recovered,
                "matches_signer": True,
            },
            {
                "method": "cast wallet verify",
                "tool_version": args.cast_version,
                "result": args.cast_result,
                "matches_signer": SIGNER[2:].lower() in args.cast_result.lower(),
            },
        ],
        "publication": {
            "uri": ETHERSCAN_PUBLICATION,
            "note": "The signer published the message and signature through Etherscan's signature verification page.",
        },
        "observed_at": acq.now(),
        "raw_evidence": store.entries,
        "limitations": [
            "The verification proves that the donor address signed these exact bytes.",
            "The deed's legal effect for each work is recorded in that lot's accession certificate as a title binding to the delivering transfer.",
        ],
    }
    acq.write_bytes(OUTPUT / "summary.json", acq.pretty_json(summary))
    acq.write_manifest(OUTPUT)
    print(f"Deed of Gift verified: {recovered} signed {MESSAGE_SHA256}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
