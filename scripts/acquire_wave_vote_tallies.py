#!/usr/bin/env python3
"""Reads the full vote tally of every Museum decision taken by a Wave vote, and keeps the API's answers.

Reads only, from the public, unauthenticated 6529 API through the repository's pinned fetch policy
(scripts/safe_fetch.py). Writes an evidence package into the folder given as the first argument, for example
evidence/wave-vote-tallies-2026-12-06:

- raw/: every API response, byte for byte as received: the Wave's settings (waves/<wave>.json), the drop
  (drops/<drop>.json), the voters the Wave counted (voters/<drop>-p<page>.json) and the vote changes
  (logs/<drop>-o<offset>.json);
- tallies/<decision>.json: one tally per decision, derived from raw/ alone;
- manifest.json: path, size, SHA-256, media type, URL and read time of every file;
- summary.json: one line per decision, with the checks.

The decisions are the repository's GOVERNANCE_DECISION records in records/governance/ and the Keys and Gates
selections in records/programs/6529NM-AP-01/outcomes/: each names its Wave and its drop.

--derive-only rebuilds tallies/, summary.json and manifest.json from an existing raw/ folder, without the network,
so a reviewer can check the derivation.

What a tally holds, per voter: the 6529 profile ID, the handle and primary wallet as the API gave them at the read,
the direction (for or against), the weight the Wave counted at its decision, the vote as last set before the
decision, and every vote change up to the decision with its time. Per decision: the Wave's rule (its type, credit,
time lock and threshold), when the proposal was posted, when the Wave decided, the Wave's own total and voter
count, and the totals of the list. Where the Wave weighs votes by time, the tally recomputes each counted weight
from the vote changes and says how many match.

A tally records what the API returned. It does not infer adoption from a total: the Wave status and the Museum's
decision record do that.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from safe_fetch import FetchPolicyError, SafeHTTPSFetcher

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.6529.io/api/"
USER_AGENT = "6529-network-museum-records/1.0"
PAGE = 100
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")
TALLY_TYPE = "WAVE_VOTE_TALLY"


class AcquireError(RuntimeError):
    pass


def utc_ms(ms: int) -> str:
    """A time in milliseconds as UTC to the millisecond, as the API's own times are."""
    return datetime.fromtimestamp(ms / 1000, UTC).strftime("%Y-%m-%dT%H:%M:%S.") + f"{ms % 1000:03d}Z"


def parse_ms(text: str) -> int:
    return int(round(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp() * 1000))


def decisions(root: Path) -> list[dict[str, Any]]:
    """Every Museum decision taken by a Wave vote, with its Wave and drop, from the repository's records."""
    out = []
    for path in sorted((root / "records" / "governance").glob("6529NM-GOV-*.json")):
        pl = json.loads(path.read_text(encoding="utf-8"))["payload"]
        src = pl.get("source") or {}
        m = re.search(r"/waves/(" + UUID.pattern + r")", src.get("uri") or "")
        if not (src.get("drop_id") and m):
            raise AcquireError(f"{path.name}: no Wave drop in source")
        out.append({"decision": pl["decision_id"], "wave_id": m.group(1), "drop_id": src["drop_id"],
                    "record": path.relative_to(root).as_posix()})
    for path in sorted((root / "records" / "programs" / "6529NM-AP-01" / "outcomes").glob("OUT-*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        se = d["selection_evidence"]
        out.append({"decision": d["record_id"], "wave_id": se["wave_id"], "drop_id": se["submission_drop_id"],
                    "record": path.relative_to(root).as_posix(), "recorded_decision_at": se.get("decision_at")})
    return out


class Reader:
    def __init__(self, folder: Path):
        self.folder = folder
        self.fetcher = SafeHTTPSFetcher()
        self.reads: dict[str, dict[str, Any]] = {}

    def get(self, rel: str, url: str, tries: int = 5) -> Any:
        """Reads one URL, keeps the bytes at raw/<rel>, and returns the parsed JSON."""
        last: Exception | None = None
        for attempt in range(tries):
            try:
                result = self.fetcher.fetch(url, method="GET", headers={"Accept": "application/json",
                                                                        "User-Agent": USER_AGENT},
                                            expires_at=datetime.now(UTC) + timedelta(seconds=60))
                status = result.observation.status
                if status != 200:
                    raise AcquireError(f"HTTP {status} from {url}")
                body = result.body
                parsed = json.loads(body.decode("utf-8"))
                path = self.folder / "raw" / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(body)
                self.reads["raw/" + rel] = {"url": url, "read_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                            "status": status}
                return parsed
            except (AcquireError, FetchPolicyError, OSError, ValueError) as exc:
                last = exc
                time.sleep(2 + 4 * attempt)
        raise AcquireError(f"{url}: {last}")


def acquire(folder: Path, items: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    reader = Reader(folder)
    for wave in sorted({i["wave_id"] for i in items}):
        reader.get(f"waves/{wave}.json", f"{API}waves/{wave}")
    for item in items:
        wave, drop = item["wave_id"], item["drop_id"]
        reader.get(f"drops/{drop}.json", f"{API}v2/drops/{drop}")
        page = 1
        while True:
            got = reader.get(f"voters/{drop}-p{page}.json",
                             f"{API}waves/{wave}/voters?drop_id={drop}&page_size={PAGE}&page={page}"
                             f"&sort=ABSOLUTE&sort_direction=DESC")
            if not got.get("next"):
                break
            page += 1
        offset = 0
        while True:
            got = reader.get(f"logs/{drop}-o{offset}.json",
                             f"{API}waves/{wave}/logs?drop_id={drop}&log_types=DROP_VOTE_EDIT&limit={PAGE}"
                             f"&offset={offset}&sort_direction=ASC")
            if len(got) < PAGE:
                break
            offset += PAGE
        print(f"read {item['decision']}", flush=True)
    return reader.reads


def load(folder: Path, rel: str) -> Any:
    return json.loads((folder / "raw" / rel).read_bytes().decode("utf-8"))


def pages(folder: Path, prefix: str) -> list[Path]:
    found = [p for p in (folder / "raw").glob(prefix + "*.json")]
    return sorted(found, key=lambda p: int(re.search(r"(\d+)\.json$", p.name).group(1)))


def time_weighted(changes: list[tuple[int, int, int]], decided: int, lock: int) -> int:
    """The mean of a voter's signed vote over the lock window that ends at the decision, rounded down, from its
    changes (time in ms, vote before, vote after), oldest first. Integer arithmetic throughout; a vote against
    is negative, so rounding down adds to its size."""
    start = decided - lock
    current = changes[0][1] if changes else 0
    t, acc = start, 0
    for at, _before, after in changes:
        if at <= start:
            current = after
            continue
        if at > decided:
            break
        acc += current * (at - t)
        t, current = at, after
    acc += current * (decided - t)
    return acc // lock


def derive(folder: Path, item: dict[str, Any], read_times: dict[str, str]) -> dict[str, Any]:
    wave_id, drop_id = item["wave_id"], item["drop_id"]
    wave = load(folder, f"waves/{wave_id}.json")
    got = load(folder, f"drops/{drop_id}.json")
    drop = got["drop"]
    ctx = drop.get("submission_context") or {}
    voting = ctx.get("voting") or {}
    wcfg = wave.get("wave") or {}
    vcfg = wave.get("voting") or {}
    status = ctx.get("status") or drop.get("drop_type")
    decided_ms = ctx.get("won_at")
    lock = wcfg.get("time_lock_ms")

    voters_raw, voter_files = [], []
    for p in pages(folder, f"voters/{drop_id}-p"):
        voters_raw += json.loads(p.read_bytes().decode("utf-8"))["data"]
        voter_files.append("raw/" + p.relative_to(folder / "raw").as_posix())
    logs, log_files = [], []
    for p in pages(folder, f"logs/{drop_id}-o"):
        logs += json.loads(p.read_bytes().decode("utf-8"))
        log_files.append("raw/" + p.relative_to(folder / "raw").as_posix())

    history: dict[str, list[tuple[int, int, int]]] = {}
    later: list[str] = []
    for e in logs:
        if e.get("action") != "DROP_VOTE_EDIT" or e.get("drop_id") != drop_id:
            raise AcquireError(f"{item['decision']}: log {e.get('id')} is not a vote change on the drop")
        at = parse_ms(e["created_at"])
        if decided_ms is not None and at > decided_ms:
            later.append(e["id"])
            continue
        c = e["contents"]
        history.setdefault(e["invoker"]["id"], []).append((at, int(c["oldVote"]), int(c["newVote"])))
    for h in history.values():
        h.sort()

    files = [f"raw/waves/{wave_id}.json", f"raw/drops/{drop_id}.json", *voter_files, *log_files]
    voters, matched, recomputed = [], 0, 0
    for v in voters_raw:
        p = v["voter"]
        counted = int(v["votes_summed"])
        h = history.get(p["id"], [])
        entry: dict[str, Any] = {
            "profile_id": p["id"],
            "handle": p.get("handle"),
            "primary_wallet": p.get("primary_address"),
            "direction": None,
            "counted": abs(counted),
        }
        sign = counted or (h[-1][2] if h else 0)
        entry["direction"] = "for" if sign > 0 else "against" if sign < 0 else "withdrawn"
        if h:
            entry["cast"] = abs(h[-1][2])
            entry["last_voted_at"] = utc_ms(h[-1][0])
            entry["changes"] = [{"at": utc_ms(at), "from": before, "to": after} for at, before, after in h]
        if lock and decided_ms is not None and h:
            recomputed += 1
            if time_weighted(h, decided_ms, lock) == counted:
                matched += 1
        voters.append(entry)
    voters.sort(key=lambda x: (-x["counted"], x["profile_id"]))
    for_total = sum(v["counted"] for v in voters if v["direction"] == "for")
    against_total = sum(v["counted"] for v in voters if v["direction"] == "against")
    no_history = sorted(v["profile_id"] for v in voters if "changes" not in v)
    unlisted = sorted(set(history) - {v["profile_id"] for v in voters}
                      - {pid for pid, h in history.items() if h[-1][2] == 0})

    vote_total = voting.get("total_votes_given")
    wave_info = {"id": wave_id, "name": wave.get("name"), "type": wcfg.get("type"),
                 "credit": vcfg.get("credit_type"), "time_lock_ms": lock,
                 "winning_threshold": wcfg.get("winning_threshold"),
                 "winning_threshold_min_duration_ms": wcfg.get("winning_threshold_min_duration_ms"),
                 "negative_votes": not vcfg.get("forbid_negative_votes", False)}
    result: dict[str, Any] = {
        "wave_serial": str(drop.get("serial_no")),
        "drop_id": drop_id,
        "drop_type": status,
        "place": voting.get("place"),
        "wave": {k: v for k, v in wave_info.items() if v is not None},
        "proposed_at": utc_ms(drop["created_at"]),
        "decision_time": utc_ms(decided_ms) if decided_ms is not None else None,
        "voting_open": voting.get("is_open"),
        "vote_total": vote_total,
        "voter_count": voting.get("voters_count"),
        "for": for_total,
        "against": against_total,
        "voters_listed": len(voters),
        "list_minus_vote_total": (for_total - against_total - vote_total) if isinstance(vote_total, int) else None,
        "recompute": {"method": "time_lock_mean", "checked": recomputed, "matching": matched} if recomputed else None,
        "voters": voters,
    }
    result = {k: v for k, v in result.items() if v is not None}
    tally: dict[str, Any] = {
        "record_type": TALLY_TYPE,
        "decision": item["decision"],
        "decision_record": item["record"],
        "read_from": min(read_times.get(f, "") for f in files),
        "read_to": max(read_times.get(f, "") for f in files),
        "result": result,
        "checks": {
            "nonzero_voters_equal_voter_count": sum(1 for v in voters if v["counted"]) == voting.get("voters_count"),
            "voters_without_changes": no_history,
            "changes_after_decision": len(later),
            "voters_with_changes_not_listed": unlisted,
        },
        "sources": {"wave": f"raw/waves/{wave_id}.json", "drop": f"raw/drops/{drop_id}.json",
                    "voters": voter_files, "changes": log_files},
        "notes": [],
    }
    if item.get("recorded_decision_at"):
        tally["recorded_decision_at"] = item["recorded_decision_at"]
    if status == "WINNER":
        tally["notes"].append("The counted weights are the Wave's record of each voter's vote at its decision, "
                              "which the API keeps unchanged for a winning drop. vote_total is the final vote the "
                              "Wave stored when it decided, kept apart from the per-voter list; "
                              "list_minus_vote_total gives the difference.")
    else:
        tally["notes"].append(f"The drop's status at the read was {status}; the Wave had not decided it, and the "
                              "weights are each voter's vote at the read.")
    if lock:
        tally["notes"].append(f"The Wave counts each vote as its mean over the {lock // 3_600_000} hours before "
                              "the decision, so a vote changed in that window counts in proportion to how long "
                              "it stood. recompute gives how many counted weights the vote changes reproduce.")
    if any(v["direction"] == "withdrawn" for v in voters):
        tally["notes"].append("A voter whose direction is withdrawn set their vote back to 0 before the lock window "
                              "began, so it counts 0; the Wave's voter_count leaves them out.")
    if any(not v["counted"] and v["direction"] != "withdrawn" for v in voters):
        tally["notes"].append("A voter with counted 0 and a vote cast set it too late in the lock window for a whole "
                              "unit of weight to count; the Wave's voter_count leaves them out.")
    tally["notes"].append("Handles and primary wallets are the API's values at the read, not at the vote.")
    return tally


def encode(value: Any) -> bytes:
    return (json.dumps(value, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def write(folder: Path, items: list[dict[str, Any]], reads: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    mpath = folder / "manifest.json"
    old = {}
    if mpath.exists():
        old = {e["path"]: e for e in json.loads(mpath.read_text(encoding="utf-8"))["entries"]}
    meta: dict[str, dict[str, Any]] = {}
    for rel, e in old.items():
        m = {k: e[k] for k in ("url", "read_at", "status") if k in e}
        if m:
            meta[rel] = m
    meta.update(reads)
    read_times = {rel: m["read_at"] for rel, m in meta.items() if "read_at" in m}
    (folder / "tallies").mkdir(parents=True, exist_ok=True)
    summary = []
    for item in items:
        t = derive(folder, item, read_times)
        (folder / "tallies" / f"{item['decision']}.json").write_bytes(encode(t))
        r = t["result"]
        summary.append({"decision": t["decision"], "drop_type": r["drop_type"],
                        "decision_time": r.get("decision_time"), "voters_listed": r["voters_listed"],
                        "voter_count": r.get("voter_count"), "for": r["for"], "against": r["against"],
                        "vote_total": r.get("vote_total"), "list_minus_vote_total": r.get("list_minus_vote_total"),
                        "recompute": r.get("recompute"),
                        "nonzero_voters_equal_voter_count": t["checks"]["nonzero_voters_equal_voter_count"]})
    (folder / "summary.json").write_bytes(encode({"record_type": "WAVE_VOTE_TALLY_SUMMARY",
                                                  "decisions": summary}))
    entries = []
    unlisted = {"manifest.json", "README.md", "review.json"}     # the manifest, its description, its review
    for p in sorted(x for x in folder.rglob("*") if x.is_file() and x.relative_to(folder).as_posix() not in unlisted):
        rel = p.relative_to(folder).as_posix()
        data = p.read_bytes()
        e = {"byte_mode": "raw", "media_type": "application/json", "path": rel,
             "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
        e.update(meta.get(rel, {}))
        entries.append(e)
    manifest = {"byte_mode": "raw", "hash_algorithm": "sha256", "record_type": "6529NM_WAVE_VOTE_TALLY_EVIDENCE",
                "method": {"script": "scripts/acquire_wave_vote_tallies.py", "api": API,
                           "authentication": "none; every read is the public, unauthenticated API"},
                "entries": entries}
    mpath.write_bytes(encode(manifest))
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folder", type=Path, help="evidence folder, e.g. evidence/wave-vote-tallies-2026-12-06")
    parser.add_argument("--derive-only", action="store_true", help="rebuild tallies from raw/ without the network")
    parser.add_argument("--only", help="comma-separated decision IDs to read")
    args = parser.parse_args(argv)
    items = decisions(ROOT)
    if args.only:
        keep = set(args.only.split(","))
        items = [i for i in items if i["decision"] in keep]
    reads = {} if args.derive_only else acquire(args.folder, items)
    summary = write(args.folder, items, reads)
    bad = 0
    for s in summary:
        rc = s["recompute"] or {}
        flag = "" if s["nonzero_voters_equal_voter_count"] else "  VOTER COUNT DIFFERS"
        bad += bool(flag)
        print(f"{s['decision']}: {s['drop_type']} {s['decision_time']} voters {s['voters_listed']} "
              f"(Wave {s['voter_count']}) for {s['for']} against {s['against']} Wave total {s['vote_total']} "
              f"(list minus total {s['list_minus_vote_total']}); recompute {rc.get('matching')}/{rc.get('checked')}{flag}")
    if bad:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
