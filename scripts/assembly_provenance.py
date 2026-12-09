#!/usr/bin/env python3
"""Earlier owners of each work in The Assembly Collection, lot 6529NM.2026.007, as one provenance line.

The line is derived, without the network, from the evidence package
``evidence/assembly-collection-raw-dao-record/``: Hugo Faz's register of the works (kept byte for byte) and the
Museum's verification results, which give each token's custody chain from its first transfer to the Museum. The
chain documents each unmarked step. RAW's decision route is the register's: a route the register calls proven rests
on RAW's own posts and is marked as RAW's own account; one it infers is marked inferred. The Museum checked the chain,
not those posts or RAW's forum, and the line says so.

The object builders for batches O1, O2 and O4 put the line in the entries they write, and add the evidence package to
the entry's Sources line. The thirty-seven entries of batch O3 are written by hand; this script replaces their
``**Provenance:**`` line and adds the package to their Sources line. ``--check`` verifies both lines in all 160
entries, and the derivation, without writing.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOT_ID = "6529NM.2026.007"
LOT_DIR = ROOT / "records" / "accessions" / LOT_ID
PACKAGE = ROOT / "evidence" / "assembly-collection-raw-dao-record"
RECORD_COMMIT = "843ff9b96da5ffe8810002bc3a1a538b6d2c4284"
REGISTER = PACKAGE / "record" / RECORD_COMMIT / "data" / "register-by-work.csv"
RAW_CUSTODY = PACKAGE / "verification" / "results" / "raw-custody.json"
RAW_PATHS = PACKAGE / "verification" / "results" / "raw-paths.json"
OTHER_PATHS = PACKAGE / "verification" / "results" / "nonraw-paths.json"

ZERO = "0x0000000000000000000000000000000000000000"
VAULT = "0xf9ff406304e9075d93a2328ce4550b87e0757a10"
SELLING = "0x0371a2b84ec5718617d83fc434f4cf0f90f421e4"
RECEIVING = "0xfeae88b979ec76ff83f96dfbb5cfca42b92b6a1f"
DONOR = "0x6daa633c23615a29471deafae351727867e7dad1"
MUSEUM = "0xbecfa2ba5a782d11e1a0e821e8f2e30b6684178c"
# Foundation's market contract holds a token while it is listed; a listing is not a change of owner.
FOUNDATION_MARKET = "0xcda72070e455bb31c7690a170224ce43623d0b6f"
ESCROW = {FOUNDATION_MARKET}
# OpenSea's shared storefront mints a token lazily: its first transfer, from the creator's address, issues it. On any
# other contract a first transfer that is not from the zero address is only the earliest the record holds.
LAZY_MINT_CONTRACTS = {"0x495f947276749ce646f68ac8c248420045cb7b5e"}
# The Sources line names the evidence package the provenance line is derived from.
SOURCE = (
    "[Hugo Faz's record of RAW DAO, with the Museum's check of it]"
    "(../../../../evidence/assembly-collection-raw-dao-record/README.md)"
)

# Hugo Faz's decision routes, by prefix, as the entries say them. The flag says whether RAW paid for the work.
ROUTES = (
    ("First Curation Committee window", "chosen by RAW's first curation committee", True),
    ("Curation Committee 2022-01", "chosen by the curation committee RAW elected in January 2022", True),
    ("Community Curation", "chosen by RAW's members in Community Curation", True),
    ("Ad hoc acquisition", "bought by RAW outside its curation rounds", True),
    ("Pre-DAO launch", "acquired at RAW's founding", True),
    ("Deposit by a Safe owner", "deposited by a signer of RAW's vault with no vote on record", False),
    ("Airdrop or mint to the Safe", "sent by its artist or platform without payment", False),
    ("Gift announced by RAW", "as a gift to RAW", False),
    ("Unclear", "", None),
)
STANDING = {"INFERRED": " (inferred)", "UNKNOWN": " (unknown)"}
# A route the register calls proven rests on RAW's own posts, which the Museum did not check.
ROUTE_STANDING = {**STANDING, "PROVEN": " (RAW's own account)"}
# A price the register calls proven is one plain ETH payment to the work's seller, which the Museum checked; the chain
# does not show what the payment bought (the register's price_basis), so the price is marked too.
PRICE_STANDING = {**STANDING, "PROVEN": " (inferred from one payment to its seller)"}
WORDS = {
    1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
    11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen",
}
MONTHS = (
    "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
    "December",
)


def day(iso: str) -> str:
    value = date.fromisoformat(iso[:10])
    return f"{value.day} {MONTHS[value.month - 1]} {value.year}"


def eth(value: float) -> str:
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return text


def custody(oid: str, hops: list[dict[str, object]]) -> list[dict[str, str]]:
    """The chain of transfers that ends at the Museum, read backwards from the Museum's own receipt.

    The verification script wrote each token's transfers in block and log order, so a transfer's place in the list
    orders two in one block. Every transfer must be on the chain, so that the chain is the token's whole history. A
    token ID minted more than once is an edition, whose other copies have transfers of their own; none of them may
    pass through a holder on the chain, or which copy went where would not be known."""
    if any(int(a["block"]) > int(b["block"]) for a, b in zip(hops, hops[1:])):
        raise SystemExit(f"{oid}: the transfers are not in block order")
    on: list[int] = []
    current = MUSEUM
    for index in range(len(hops) - 1, -1, -1):
        if str(hops[index]["to"]).lower() == current:
            on.append(index)
            current = str(hops[index]["from"]).lower()
            if current == ZERO:
                break
    on.reverse()
    chain = [{"date": str(hops[i]["date"]), "from": str(hops[i]["from"]).lower(), "to": str(hops[i]["to"]).lower()}
             for i in on]
    off = [hop for index, hop in enumerate(hops) if index not in on]
    mints = sum(str(hop["from"]).lower() == ZERO for hop in hops)
    if off and mints < 2:
        raise SystemExit(f"{oid}: {len(off)} of {len(hops)} transfers are not on the chain to the Museum")
    holders = {hop["to"] for hop in chain}
    if any({str(hop["from"]).lower(), str(hop["to"]).lower()} & holders for hop in off):
        raise SystemExit(f"{oid}: another copy of the edition passed through a holder on the chain")
    return chain


def load() -> dict[str, dict[str, object]]:
    rows = list(csv.DictReader(io.StringIO(REGISTER.read_bytes().decode("utf-8"))))
    register = {row["museum_object_id"]: row for row in rows if row["in_museum_160"] == "yes"}
    chains: dict[str, list[dict[str, str]]] = {}
    for source in (RAW_PATHS, OTHER_PATHS):
        for item in json.loads(source.read_text(encoding="utf-8")):
            chains[item["object"]] = custody(item["object"], item["hops"])
    if sorted(register) != sorted(chains) or len(register) != 160:
        raise SystemExit("register and custody chains do not cover the same 160 works")
    # The verification's own walk of the 130 RAW works must agree, and must have found no issue.
    for item in json.loads(RAW_CUSTODY.read_text(encoding="utf-8")):
        walked = [{"date": h["date"], "from": h["from"].lower(), "to": h["to"].lower()} for h in item["custody"]]
        if item["issues"] or walked != chains[item["object"]]:
            raise SystemExit(f"{item['object']}: the verification's custody chain differs or has issues")
    return {oid: {"row": register[oid], "chain": chains[oid]} for oid in register}


def route_phrase(row: dict[str, str]) -> tuple[str, bool | None]:
    for prefix, phrase, paid in ROUTES:
        if row["decision_route"].startswith(prefix):
            return (phrase + ROUTE_STANDING[row["route_status"]] if phrase else ""), paid
    raise SystemExit(f"unmapped decision route: {row['decision_route']!r}")


def price_phrase(row: dict[str, str]) -> str:
    status = row["price_status"]
    if status == "UNKNOWN":
        return "price unknown"
    if status == "NONE-EXPECTED":
        return ""
    value = float(row["eth_net_per_token"])
    size = int(row["group_size"] or 1)
    if size > 1:
        return (
            f"at about {eth(value)} ETH net (inferred: an even share of one payment for "
            f"{WORDS[size]} works)"
        )
    return f"at {eth(value)} ETH net" + PRICE_STANDING[status]


def held(first_owner: str, addresses: list[str]) -> str:
    """The addresses that held the token after its first owner, counted once each; a return to the first owner and a
    market's escrow add none."""
    count = len(dict.fromkeys(address for address in addresses if address not in ESCROW and address != first_owner))
    if not count:
        return ""
    return f" and held at {WORDS.get(count, str(count))} further address" + ("es" if count > 1 else "")


ASSEMBLY = "an address inferred to be Assembly's"


def line(oid: str, item: dict[str, object]) -> str:
    """Four short sentences: the token's origin, RAW DAO, the sale to Assembly, and the gift."""
    row: dict[str, str] = item["row"]  # type: ignore[assignment]
    chain: list[dict[str, str]] = item["chain"]  # type: ignore[assignment]
    first = chain[0]
    if first["from"] == ZERO:
        verb = "Minted"
    elif row["contract"].lower() in LAZY_MINT_CONTRACTS:
        verb = "Issued"
    else:
        verb = ""      # the mint is not in the record: say only when the first transfer on record was

    def origin(target: str, date_text: str, rest: str) -> str:
        """The first sentence: the token's mint or first recorded transfer, to `target` (or to an owner the line then
        follows, when `target` is empty)."""
        if verb and target:
            return f"{verb} to {target} on {date_text}{rest}."
        if verb:
            return f"{verb} on {date_text}{rest}."
        if target:
            return f"Its first recorded transfer took it to {target} on {date_text}{rest}."
        return f"First recorded on {date_text}{rest}."

    entry = next((i for i, hop in enumerate(chain) if hop["to"] == RECEIVING), None)
    vault = next((i for i, hop in enumerate(chain) if hop["to"] == VAULT), None)
    stop = vault if vault is not None else entry
    if stop is None or entry is None:
        raise SystemExit(f"{oid}: the chain never reaches the receiving address")
    further = held(first["to"], [hop["to"] for hop in chain[1:stop]])
    sentences: list[str] = []
    route = ""
    if vault is not None:
        route, paid = route_phrase(row)
        price = price_phrase(row) if paid else ""
        detail = "".join(f", {part}" for part in (route, price) if part)
        if stop == 0:
            sentences.append(origin("RAW DAO's vault", day(first["date"]), detail))
        else:
            sentences.append(origin("", day(first["date"]), further))
            sentences.append(f"It entered RAW DAO's vault on {day(chain[vault]['date'])}{detail}.")
        if not route:
            sentences.append("How RAW came to hold it is unknown.")
        between = [hop for hop in chain[vault + 1:entry] if hop["to"] not in ESCROW]
        if any(hop["to"] != SELLING for hop in between):
            raise SystemExit(f"{oid}: unexpected holder between RAW's vault and Assembly")
        if between and between[0]["date"] == chain[entry]["date"]:
            sentences.append(
                f"On {day(between[0]['date'])} it went to the address that ran RAW's sale and on to {ASSEMBLY}."
            )
        elif between:
            sentences.append(
                f"It went to the address that ran RAW's sale on {day(between[0]['date'])}, and to {ASSEMBLY} on "
                f"{day(chain[entry]['date'])}."
            )
        else:
            sentences.append(f"It went straight to {ASSEMBLY} on {day(chain[entry]['date'])}.")
    elif stop == 0:
        sentences.append(origin(ASSEMBLY, day(first["date"]), ""))
    else:
        sentences.append(origin("", day(first["date"]), further))
        sentences.append(f"It reached {ASSEMBLY} on {day(chain[entry]['date'])}.")
    donor = next(hop for hop in chain if hop["to"] == DONOR)
    if donor["from"] != RECEIVING:
        raise SystemExit(f"{oid}: punk6529 received it from {donor['from']}, not from the receiving address")
    museum = chain[-1]
    if museum["to"] != MUSEUM or museum["from"] != DONOR:
        raise SystemExit(f"{oid}: the chain does not end with the gift to the Museum")
    sentences.append(
        f"punk6529 acquired it on {day(donor['date'])} and gave it to the 6529 Network Museum on "
        f"{day(museum['date'])}."
    )
    sentences.append("The chain documents each unmarked step.")
    if route:
        sentences.append(
            "Hugo Faz's record gives the route, drawing on RAW's posts and forum, which the Museum has not checked."
        )
    return "**Provenance:** " + " ".join(sentences)


def cite(sources: str) -> str:
    """An entry's Sources line with the evidence package added before its closing full stop."""
    if SOURCE in sources:
        return sources
    if not sources.endswith("."):
        raise SystemExit(f"a Sources line does not end with a full stop: {sources[-40:]!r}")
    return f"{sources[:-1]}; {SOURCE}."


_CACHE: dict[str, str] | None = None


def lines() -> dict[str, str]:
    global _CACHE
    if _CACHE is None:
        _CACHE = {oid: line(oid, item) for oid, item in sorted(load().items())}
    return _CACHE


def provenance_line(oid: str) -> str:
    return lines()[oid]


def entries() -> list[Path]:
    """The lot's object entries that carry a ``**Provenance:**`` line: all 160 once the builders have run."""
    paths = []
    for path in sorted((LOT_DIR / "public").glob(f"{LOT_ID}.[0-9][0-9][0-9].md")):
        if any(text.startswith("**Provenance:** ") for text in path.read_text(encoding="utf-8").split("\n")):
            paths.append(path)
    return paths


def updated(path: Path) -> bytes:
    oid = path.stem
    out = []
    for text in path.read_bytes().decode("utf-8").split("\n"):
        # A builder's line ends in two spaces, a Markdown line break; keep whatever ending the entry has.
        ending = text[len(text.rstrip(" ")):]
        if text.startswith("**Provenance:** "):
            text = provenance_line(oid) + ending
        elif text.startswith(("Sources: ", "**Sources:** ")):
            text = cite(text.rstrip(" ")) + ending
        out.append(text)
    return "\n".join(out).encode("utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="verify the entries without writing")
    args = parser.parse_args(argv)
    lines()
    stale = []
    paths = entries()
    if len(paths) != 160:
        print(f"Assembly provenance: {len(paths)} entries carry a provenance line, not 160")
        return 1
    for path in paths:
        data = updated(path)
        if args.check:
            if path.read_bytes() != data:
                stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.write_bytes(data)
    if stale:
        print("Assembly provenance lines are stale:\n" + "\n".join(f"- {item}" for item in stale))
        return 1
    print("Assembly provenance: 160 lines derived; 160 entries current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
