"""Plans release 17 of the Museum catalog on the beta.3 Sepolia registry 0xD21b24aE64D82685B0752db11Fe6af473999A55C:
the manifest and header, and one publish call per record with its expected prior version (0 for a new subject, the
current version for a new version). Sends nothing, pins nothing, signs nothing.

  python plan_r17.py --draft     the file index's CID computed locally (fileindex.mjs), for simulation only

Reads museum-b3r17/build (records.json, payloads, file-index.local.json) and the schema IDs from profile.json of
toolkit v0.7.2. Writes manifest.json and plan.json. The manifest has release 1's format and members, with each
row's version. A manifest or file index over 1 MiB takes the CID of its UnixFS layout (CIDv1, raw leaves, 1 MiB
chunks); plan_r17.py stops if the manifest passes 1 MiB, since the header names its raw CID. Each record's CID is
the raw CID of its payload's bytes, which must equal records.json's rawCid. plan.json carries the local index's
rootBytes and rootSha256 (hex), which gateway.mjs checks before serving it. With no record to publish it writes an
empty plan and says so."""
import base64, hashlib, json, pathlib, sys
if not __debug__:
    sys.exit("run without -O")
HERE = pathlib.Path(__file__).resolve().parent
S = HERE.parent
BUILD = S / "museum-b3r17" / "build"
sys.path.insert(0, str(S / "toolkit-0.7.2" / "profile" / "tools"))  # toolkit v0.7.2 (bec0b1d)
import rfc8785  # noqa: E402
from Crypto.Hash import keccak  # noqa: E402
sys.path.insert(0, str(S / "museum-b3r17"))
import unixfs  # noqa: E402
from eth_abi import encode  # noqa: E402

CHAIN_ID = 11155111
ADDRESS = "0xD21b24aE64D82685B0752db11Fe6af473999A55C"
REGISTRY = f"eip155:{CHAIN_ID}:{ADDRESS.lower()}"
PREDECESSOR = "eip155:11155111:0x10e1c00d13c9281d9aed0c8581c41fea95c2bc03"
PROFILE = S / "toolkit-0.7.2" / "profile"
JCS_ID = bytes.fromhex("886c7c89c308c459ca8a626e0ef36a5ea9f4c7a7b56aaf86c71a2ddf3b4f9044")
HASHREF = "(uint16,bytes32,bytes32)"
RECORD = f"(bytes32,bytes32,bytes32,{HASHREF},uint64,bytes,bytes32,string,uint32)"
RELEASE = 17
FIRST_SEQUENCE = 5470     # releases 1 to 16 hold sequences 1 to 5,469
MAX_LABEL = 256           # v1.0.0-beta.3 (PUB-4, REL-3)
if "--draft" not in sys.argv:
    sys.exit("a dry run: run plan_r17.py --draft (no pin step)")


def need(ok, msg):
    if not ok:
        sys.exit(msg)


def k(b):
    h = keccak.new(digest_bits=256); h.update(b); return h.digest()


def raw_cid(b):
    return "b" + base64.b32encode(b"\x01\x55\x12\x20" + hashlib.sha256(b).digest()).decode().lower().rstrip("=")


def call(sig, types, values):
    return "0x" + (k(sig.encode())[:4] + encode(types, values)).hex()


src = json.loads((BUILD / "records.json").read_text(encoding="utf8"))
need(src["registry"] == REGISTRY and src["profile"] == "PRV_PROFILE_V1.2" and src["release"] == RELEASE,
     f"records.json is release {src['release']} of {src['registry']}, {src['profile']}: not release {RELEASE} of {REGISTRY}")
prof = json.loads((PROFILE / "profile.json").read_text(encoding="utf8"))
ids = {x["literal"]: x["id"] for x in prof["recordTypes"] + prof["schemas"]}
state = json.loads((HERE / "beta3-state.json").read_text(encoding="utf8"))
need(state.get("failures") == [], f"beta3-state.json records failures: {str(state.get('failures'))[:500]}")
need(state["overview"]["sequenceCount"] == FIRST_SEQUENCE - 1 and state["overview"]["releaseCount"] == RELEASE - 1,
     f"beta3-state.json reads {state['overview']['releaseCount']} releases and {state['overview']['sequenceCount']} "
     f"sequences: not the state release {RELEASE} follows")
commit = src["museumCommit"]
if not src["records"]:
    plan = {"registry": REGISTRY, "address": ADDRESS, "release": RELEASE, "draft": True, "empty": True,
            "museumCommit": commit, "records": []}
    (HERE / "manifest.json").unlink(missing_ok=True)
    (HERE / "plan.json").write_text(json.dumps(plan, indent=1))
    print(f"Museum {commit}: nothing to publish; release 17 would hold no record, so there is no release to open")
    sys.exit(0)
root_bytes = (BUILD / "file-index.local.json").read_bytes()   # fileindex.mjs: every CID computed locally
root_hex = unixfs.file_node(root_bytes)[0]                       # raw CID up to 1 MiB, dag-pb root above
root_cid = unixfs.cid_text(root_hex)
records, rows = [], []
for r in src["records"]:
    lid = r["local_id"]
    b = (BUILD / r["payload"]).read_bytes()
    cid = b"\x01\x55\x12\x20" + hashlib.sha256(b).digest()     # the payload's raw CID: the plan's and the manifest's
    need("0x" + cid.hex() == r["rawCid"], f"{lid}: records.json's rawCid {r['rawCid']} is not its payload's 0x{cid.hex()}")
    need("0x" + k(b).hex() == r["contentHash"], f"{lid}: the payload's keccak256 is not records.json's contentHash")
    need(r["schema"].endswith("_V1.2") and "0x" + k(r["schema"].encode()).hex() == ids[r["schema"]],
         f"{lid}: schema {r['schema']} is not a V1.2 schema of profile.json")
    need(len(r["label"].encode()) <= MAX_LABEL, f"{lid}: the label is over {MAX_LABEL} bytes")
    need(r["version"] == r["priorVersion"] + 1, f"{lid}: version {r['version']} does not follow {r['priorVersion']}")
    cur = state["subjects"].get(lid)
    need((cur["version"] if cur else 0) == r["priorVersion"],
         f"{lid}: the registry holds version {cur['version'] if cur else 0}, records.json expects {r['priorVersion']}")
    need(0 < r["effectiveAt"] < 1 << 40, f"{lid}: effectiveAt {r['effectiveAt']} is out of range")
    records.append({"path": lid, "recordType": r["record_type"], "subjectId": r["subjectId"],
                    "schemaId": ids[r["schema"]], "digest": r["contentHash"], "effectiveAt": r["effectiveAt"],
                    "cid": "0x" + cid.hex(), "label": r["label"], "reason": r["reason"], "version": r["version"],
                    "expectedVersion": r["priorVersion"]})
    rows.append({"local_id": lid, "record_type": r["record_type"], "subject_id": r["subjectId"],
                 "version": r["version"], "digest": r["contentHash"], "cid": unixfs.cid_text(cid)})
need(len({x["subjectId"] for x in records}) == len(records), "two records name the same subject")
manifest = {"kind": "6529-provenance release manifest v1", "registry": REGISTRY, "predecessor": PREDECESSOR,
            "profile": "PRV_PROFILE_V1.2", "catalog": src["catalogId"], "museum_commit": commit, "root_cid": root_cid,
            "records": rows}
mjcs = rfc8785.dumps(manifest)
need(len(mjcs) <= 1 << 20, f"the manifest is {len(mjcs)} bytes, over 1 MiB: its CID must come from the UnixFS layout")
label = f"6529 Network Museum catalog 6529NM-PUBCAT-{commit[:7]}, profile V1.2, release {RELEASE}"
need(len(label.encode()) <= MAX_LABEL, f"the release label is over {MAX_LABEL} bytes")
header = (b"\x01\x55\x12\x20" + hashlib.sha256(mjcs).digest(), (1, k(mjcs), JCS_ID), root_hex, b"\x00" * 32,
          bytes.fromhex(commit), label)
open_release = call(f"openRelease((bytes,{HASHREF},bytes,bytes32,bytes20,string))",
                    [f"(bytes,{HASHREF},bytes,bytes32,bytes20,string)"], [header])
for r in records:
    t = (bytes.fromhex(r["subjectId"][2:]), k(r["recordType"].encode()), bytes.fromhex(r["schemaId"][2:]),
         (1, bytes.fromhex(r["digest"][2:]), JCS_ID), r["effectiveAt"], bytes.fromhex(r["cid"][2:]), b"\x00" * 32,
         r["label"], r["expectedVersion"])
    r["publishOne"] = call(f"publish(uint32,{RECORD}[])", ["uint32", RECORD + "[]"], [RELEASE, [t]])
plan = {"registry": REGISTRY, "address": ADDRESS, "release": RELEASE, "firstSequence": FIRST_SEQUENCE, "draft": True,
        "manifestDigest": "0x" + k(mjcs).hex(), "manifestCid": raw_cid(mjcs), "manifestBytes": len(mjcs),
        "rootCid": root_cid, "rootBytes": len(root_bytes), "rootSha256": hashlib.sha256(root_bytes).hexdigest(),
        "museumCommit": commit, "label": label,
        "registryAtBlock": state["block"], "openRelease": open_release, "records": records}
# both outputs are encoded before either is written (review fix, release 2 on mainnet): the earlier plan goes
# first, so that it never stands beside the new manifest, and the new plan comes last
plan_text = json.dumps(plan, indent=1)
(HERE / "plan.json").unlink(missing_ok=True)
(HERE / "manifest.json").write_bytes(mjcs)
(HERE / "plan.json").write_text(plan_text)
print(f"release {RELEASE}: {len(records)} records ({sum(r['expectedVersion'] == 0 for r in records)} new subjects, "
      f"{sum(r['expectedVersion'] > 0 for r in records)} new versions); manifest {plan['manifestDigest']} "
      f"{plan['manifestCid']} ({len(mjcs):,} bytes); root {root_cid} ({len(root_bytes):,} bytes, draft, not pinned); "
      f"label \"{label}\"")
