"""Checks for the provenance lines of The Assembly Collection's object entries (lot 6529NM.2026.007)."""

from __future__ import annotations

import copy
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import assembly_provenance as provenance  # noqa: E402

TAIL = (
    "punk6529 acquired it on 4 November 2026 and gave it to the 6529 Network Museum on 29 November 2026. "
    "The chain documents each unmarked step."
)
ROUTE_NOTE = " Hugo Faz's record gives the route, drawing on RAW's posts and forum, which the Museum has not checked."
SALE_JANUARY = (
    "It went to the address that ran RAW's sale on 8 January 2025, and to an address inferred to be Assembly's on "
    "22 January 2025. "
)
# Each line in full, for the cases the derivation has to get right.
EXPECTED = {
    # Foundation's market contract held the token while it was listed; it is not counted as a holder.
    "6529NM.2026.007.024": (
        "Minted on 13 April 2021 and held at three further addresses. It reached an address inferred to be "
        "Assembly's on 11 July 2023. " + TAIL
    ),
    # Not from the zero address, and not on a lazy-mint contract: only the first transfer on record is known.
    "6529NM.2026.007.080": (
        "Its first recorded transfer took it to RAW DAO's vault on 1 September 2022, sent by its artist or platform "
        "without payment (RAW's own account). " + SALE_JANUARY + TAIL + ROUTE_NOTE
    ),
    # One of the two works that left the vault on 5 May 2024; one payment covered five works.
    "6529NM.2026.007.095": (
        "Minted on 5 August 2022 and held at one further address. It entered RAW DAO's vault on 10 August 2022, "
        "bought by RAW outside its curation rounds (RAW's own account), at about 5 ETH net (inferred: an even share "
        "of one payment for five works). It went to the address that ran RAW's sale on 5 May 2024, and to an "
        "address inferred to be Assembly's on 22 January 2025. " + TAIL + ROUTE_NOTE
    ),
    # An edition of 46 copies minted to 45 addresses; it passed through the selling address on the day of the sale.
    "6529NM.2026.007.107": (
        "Minted to RAW DAO's vault on 27 January 2023, sent by its artist or platform without payment (inferred). "
        "On 22 January 2025 it went to the address that ran RAW's sale and on to an address inferred to be "
        "Assembly's. " + TAIL + ROUTE_NOTE
    ),
    # OpenSea's shared storefront: the first transfer from the creator issues the token.
    "6529NM.2026.007.110": (
        "Issued on 3 May 2022. It entered RAW DAO's vault on 3 May 2022, chosen by RAW's members in Community "
        "Curation (RAW's own account), at 3.52 ETH net (inferred). It went to the address that ran RAW's sale on "
        "13 January 2025, and to an address inferred to be Assembly's on 22 January 2025. " + TAIL + ROUTE_NOTE
    ),
    "6529NM.2026.007.001": (
        "Minted on 21 January 2022 and held at one further address. It entered RAW DAO's vault on 10 March 2022, "
        "chosen by the curation committee RAW elected in January 2022 (inferred), at about 3.13 ETH net (inferred: "
        "an even share of one payment for three works). " + SALE_JANUARY + TAIL + ROUTE_NOTE
    ),
    # The register's route is Unclear.
    "6529NM.2026.007.079": (
        "Minted on 30 March 2022. It entered RAW DAO's vault on 5 July 2022. How RAW came to hold it is unknown. "
        + SALE_JANUARY + TAIL
    ),
    "6529NM.2026.007.005": "Minted to an address inferred to be Assembly's on 2 January 2025. " + TAIL,
    # The register calls this price proven: one payment to the seller, which the chain does not tie to the work.
    "6529NM.2026.007.060": (
        "Minted on 1 August 2022 and held at one further address. It entered RAW DAO's vault on 8 September "
        "2022, chosen by RAW's members in Community Curation "
        "(inferred), at 1 ETH net (inferred from one payment to its seller). It went to the address that ran RAW's "
        "sale on 19 January 2025, and to an address inferred to be Assembly's on 22 January 2025. " + TAIL + ROUTE_NOTE
    ),
}

ZERO = provenance.ZERO
A, B, C, D = ("0x" + letter * 40 for letter in "abcd")


def hop(block: int, sender: str, receiver: str) -> dict[str, object]:
    return {"block": block, "date": "2022-01-01", "from": sender, "to": receiver, "tx": "0x"}


class AssemblyProvenanceTest(unittest.TestCase):
    def test_every_entry_carries_its_current_line(self) -> None:
        paths = provenance.entries()
        self.assertEqual(len(paths), 160)
        for path in paths:
            with self.subTest(entry=path.name):
                self.assertEqual(path.read_bytes(), provenance.updated(path))
                sources = [text for text in path.read_text(encoding="utf-8").split("\n") if "Sources:" in text[:13]]
                self.assertEqual(len(sources), 1)
                self.assertIn(provenance.SOURCE, sources[0])

    def test_expected_lines(self) -> None:
        lines = provenance.lines()
        for oid, text in EXPECTED.items():
            with self.subTest(object=oid):
                self.assertEqual(lines[oid], "**Provenance:** " + text)

    def test_raw_and_other_works(self) -> None:
        lines = provenance.lines()
        raw = [oid for oid, text in lines.items() if "RAW DAO's vault" in text]
        self.assertEqual(len(raw), 130)
        self.assertEqual(sum("(RAW's own account)" in text for text in lines.values()), 33)
        self.assertEqual(sum(ROUTE_NOTE.strip() in text for text in lines.values()), 128)
        self.assertEqual(sum("How RAW came to hold it is unknown." in text for text in lines.values()), 2)
        self.assertEqual(sum("(inferred from one payment to its seller)" in text for text in lines.values()), 6)
        unmarked = r"ETH net(?! \()"
        self.assertEqual([oid for oid, text in lines.items() if re.search(unmarked, text)], [])
        for oid, text in lines.items():
            with self.subTest(object=oid):
                self.assertIn("inferred to be Assembly's", text)
                self.assertIn("gave it to the 6529 Network Museum on 29 November 2026.", text)
                self.assertNotRegex(text, r"6529NM-[A-Z]|0x[0-9a-fA-F]{6}")
                self.assertNotIn("RAW's own record", text)

    def test_two_transfers_in_one_block_follow_log_order(self) -> None:
        hops = [
            hop(1, ZERO, A),
            hop(2, A, B),
            hop(2, B, provenance.DONOR),
            hop(3, provenance.DONOR, provenance.MUSEUM),
        ]
        chain = provenance.custody("test", hops)
        self.assertEqual([step["to"] for step in chain], [A, B, provenance.DONOR, provenance.MUSEUM])

    def test_a_transfer_off_the_chain_stops_the_script(self) -> None:
        hops = [
            hop(1, ZERO, A),
            hop(2, C, D),
            hop(3, A, provenance.DONOR),
            hop(4, provenance.DONOR, provenance.MUSEUM),
        ]
        with self.assertRaises(SystemExit):
            provenance.custody("test", hops)

    def test_transfers_out_of_block_order_stop_the_script(self) -> None:
        hops = [hop(2, ZERO, A), hop(1, A, provenance.DONOR), hop(3, provenance.DONOR, provenance.MUSEUM)]
        with self.assertRaises(SystemExit):
            provenance.custody("test", hops)

    def test_an_edition_keeps_other_copies_off_its_chain(self) -> None:
        hops = [
            hop(1, ZERO, A),
            hop(1, ZERO, C),
            hop(2, C, D),
            hop(3, A, provenance.DONOR),
            hop(4, provenance.DONOR, provenance.MUSEUM),
        ]
        chain = provenance.custody("test", hops)
        self.assertEqual([step["to"] for step in chain], [A, provenance.DONOR, provenance.MUSEUM])
        through_holder = hops[:2] + [hop(2, C, provenance.DONOR)] + hops[3:]
        with self.assertRaises(SystemExit):
            provenance.custody("test", through_holder)

    def test_a_return_to_the_first_owner_is_not_another_holder(self) -> None:
        escrow = provenance.FOUNDATION_MARKET
        self.assertEqual(provenance.held(A, [B, A, escrow, B, C]), " and held at two further addresses")
        self.assertEqual(provenance.held(A, [escrow, A]), "")

    def test_the_gift_must_come_from_the_receiving_address(self) -> None:
        item = copy.deepcopy(provenance.load()["6529NM.2026.007.005"])
        donor = next(step for step in item["chain"] if step["to"] == provenance.DONOR)
        donor["from"] = A
        with self.assertRaises(SystemExit):
            provenance.line("6529NM.2026.007.005", item)


if __name__ == "__main__":
    unittest.main()
