"""Shared helpers for the mainnet release tools: hashing, CIDs, ABI encoding, a JSON-RPC client and the settings
file. Reads no key and sends nothing.

The settings file (mainnet.json) names the chain, the owner Safe, the publisher address, the salt, the folders and
the toolkit. Every tool takes it with --config; see README.md."""
from __future__ import annotations

import base64
import hashlib
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

from Crypto.Hash import keccak
from eth_abi import decode, encode

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unixfs  # noqa: E402

CREATE2_DEPLOYER = "0x4e59b44847b379578588920cA78FbF26c0B4956C"
CREATE2_DEPLOYER_CODEHASH = "0x2fa86add0aed31f33a762c9d88e807c475bd51d0f52bd0955754b2608f7e4989"
# The MultiSendCallOnly Safe{Wallet} batches through for each Safe version: the one of the Safe's own version
# (safe-wallet-monorepo, _tryDeploymentVersions), at its canonical address and code hash in safe-deployments.
MULTI_SEND_BY_VERSION = {
    "1.5.0": ("0xA83c336B20401Af773B6219BA5027174338D1836", "0xcdbdcec38d2f1c7d961b0029ff8416b7e86e9974d6f0e9c9580c7d17fcfb6663"),
    "1.4.1": ("0x9641d764fc13c8B624c04430C7356C1C7C8102e2", "0xecd5bd14a08c5d2122379900b2f272bdf107a7e92423c10dd5fe3254386c9939"),
    "1.3.0": ("0x40A2aCCbd92BCA938b02010E17A5b8929b49130D", "0xa9865ac2d9c7a1591619b188c4d88167b50df6cc0c5327fcbd1c8c75f7c066ad"),
}
JCS_ID = bytes.fromhex("886c7c89c308c459ca8a626e0ef36a5ea9f4c7a7b56aaf86c71a2ddf3b4f9044")  # keccak256("RFC8785_JCS")
TX_GAS_CAP = 1 << 24          # EIP-7825, mainnet since Fusaka
HASHREF = "(uint16,bytes32,bytes32)"
RECORD = f"(bytes32,bytes32,bytes32,{HASHREF},uint64,bytes,bytes32,string,uint32)"
RELEASE_INPUT = f"(bytes,{HASHREF},bytes,bytes32,bytes20,string)"
# IProvenanceRegistry.Release of v1.0.0: releaseId, isSealed, openedAt, sealedAt, firstSequence, recordCount,
# openedBy, sealedBy, manifestCid, manifestHash, rootCid, arweaveId, sourceCommit, label
RELEASE_T = f"(uint32,bool,uint40,uint40,uint32,uint32,address,address,bytes,{HASHREF},bytes,bytes32,bytes20,string)"
SEPOLIA_REGISTRY = "eip155:11155111:0xd21b24ae64d82685b0752db11fe6af473999a55c"   # the predecessor


def k256(b: bytes) -> bytes:
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


def hx(b: bytes) -> str:
    return "0x" + b.hex()


def unhex(s: str) -> bytes:
    return bytes.fromhex(s[2:] if s.startswith("0x") else s)


def sel(sig: str) -> bytes:
    return k256(sig.encode())[:4]


def call_data(sig: str, types: list[str], values: list) -> str:
    return hx(sel(sig) + encode(types, values))


def raw_cid(b: bytes) -> bytes:
    return unixfs.raw_cid(b)


def cid_text(cid: bytes) -> str:
    return unixfs.cid_text(cid)


def cid_bytes(text: str) -> bytes:
    if not text.startswith("b"):
        raise ValueError(f"{text}: not a base32 CIDv1")
    s = text[1:].upper()
    return base64.b32decode(s + "=" * (-len(s) % 8))


def checksum(addr: str) -> str:
    a = addr.lower().removeprefix("0x")
    h = k256(a.encode()).hex()
    return "0x" + "".join(c.upper() if c.isalpha() and int(h[i], 16) >= 8 else c for i, c in enumerate(a))


def subject_id(ns: str, record_type: str, local_id: str) -> str:
    """profile docs/subject-ids.md, derivation v1."""
    return hx(k256(f"{ns}.subject.{record_type.lower()}.v1:{local_id}".encode()))


def predict(owner: str, salt: str, creation_code: bytes) -> tuple[str, bytes]:
    """(address, init code hash) of a registry deployed through the CREATE2 deployer."""
    init_hash = k256(creation_code + encode(["address"], [owner]))
    a = k256(b"\xff" + unhex(CREATE2_DEPLOYER) + unhex(salt) + init_hash)[12:]
    return checksum(hx(a)), init_hash


def need(ok, msg: str):
    if not ok:
        sys.exit(f"STOP: {msg}")


def load_json(p) -> dict:
    return json.loads(pathlib.Path(p).read_text(encoding="utf8"))


def write_json(p, value, indent=1):
    pathlib.Path(p).write_text(json.dumps(value, indent=indent, ensure_ascii=False) + "\n", encoding="utf8")


class Config:
    """mainnet.json, with every path made absolute against the file's folder."""

    def __init__(self, path: str):
        self.path = pathlib.Path(path).resolve()
        c = load_json(self.path)
        self.raw = c
        base = self.path.parent
        self.chain_id: int = c["chainId"]
        self.rpc: str = c["rpc"]
        self.owner: str = checksum(c["owner"])
        self.publisher: str = checksum(c["publisher"])
        self.salt: str = c["salt"]
        self.registry: str = checksum(c["registry"]) if c.get("registry") else ""
        self.deploy_day: str = c["deployDay"]
        self.work = (base / c["work"]).resolve()
        self.toolkit = (base / c["toolkit"]).resolve()
        self.provenance = (base / c["provenanceRepo"]).resolve()
        self.state = (base / c["sepoliaState"]).resolve()
        self.overlay = (base / c["overlayBuild"]).resolve() if c.get("overlayBuild") else None
        self.file_index = (base / c["fileIndex"]).resolve()
        # The Sepolia build whose files.json, extra/ and records.json (museumRepo, museumCommit) give the bytes of
        # every file the index lists: the overlay by default.
        fb = c.get("filesBuild") or c.get("overlayBuild")
        self.files_build = (base / fb).resolve() if fb else None
        # A Museum clone holding the commits files.json names, read with git only; records.json's museumRepo if unset.
        self.museum_repo = str((base / c["museumRepo"]).resolve()) if c.get("museumRepo") else ""
        self.runtime_hash: str = c["runtimeCodeHash"]
        self.creation_hash: str = c["creationCodeHash"]
        self.max_fee_gwei: float = c.get("maxFeeGwei", 3.0)
        self.tip_gwei: float = c.get("tipGwei", 0.05)
        self.target_gas: int = c.get("targetGas", 15_000_000)
        # How release 1 relates to the Sepolia registry: "fresh" (each record initial; no predecessor named), the
        # owner's choice for release 1, or "migration" (each record moved from it, the declaration's predecessor).
        self.lineage: str = c.get("lineage", "fresh")
        need(self.lineage in ("migration", "fresh"), f"lineage {self.lineage}: migration or fresh")

    @property
    def caip_registry(self) -> str:
        return f"eip155:{self.chain_id}:{self.registry.lower()}"


class Rpc:
    """A JSON-RPC client that retries a public endpoint's rate limits and transient errors. It holds no key."""

    def __init__(self, url: str, quiet: bool = False):
        self.url = url
        self.quiet = quiet
        self._id = 0

    def raw(self, method: str, params: list):
        last = None
        for attempt in range(10):
            self._id += 1
            body = json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params}).encode()
            req = urllib.request.Request(self.url, body, {"content-type": "application/json",
                                                          "user-agent": "6529-museum-release"})
            try:
                return json.load(urllib.request.urlopen(req, timeout=120))
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code not in (408, 425, 429, 500, 502, 503, 504):
                    raise
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last = str(e)
            time.sleep(min(30, 2 + 3 * attempt))
        raise RuntimeError(f"{method}: the endpoint did not answer after 10 tries ({last})")

    def __call__(self, method: str, *params):
        r = self.raw(method, list(params))
        if "error" in r:
            raise RpcError(method, r["error"])
        return r["result"]

    def chain_id(self) -> int:
        return int(self("eth_chainId"), 16)

    def block(self, tag="latest") -> dict:
        return self("eth_getBlockByNumber", tag, False)

    def code(self, addr: str, block="latest") -> bytes:
        return unhex(self("eth_getCode", addr, block))

    def balance(self, addr: str, block="latest") -> int:
        return int(self("eth_getBalance", addr, block), 16)

    def nonce(self, addr: str, block="latest") -> int:
        return int(self("eth_getTransactionCount", addr, block), 16)

    def call(self, to: str, data: str, frm: str | None = None, block="latest") -> bytes:
        tx = {"to": to, "data": data}
        if frm:
            tx["from"] = frm
        return unhex(self("eth_call", tx, block))

    def estimate(self, frm: str, to: str, data: str, block="latest") -> int:
        return int(self("eth_estimateGas", {"from": frm, "to": to, "data": data}, block), 16)

    def receipt(self, txh: str) -> dict | None:
        return self("eth_getTransactionReceipt", txh)

    def client_version(self) -> str:
        try:
            return self("web3_clientVersion")
        except RpcError:
            return ""


class RpcError(Exception):
    def __init__(self, method, err):
        self.method, self.err = method, err
        super().__init__(f"{method}: {err.get('message')} {err.get('data', '')}")

    @property
    def data(self) -> str:
        d = self.err.get("data")
        if isinstance(d, dict):
            d = d.get("data")
        return d if isinstance(d, str) else ""


# The registry's custom errors that a release can meet, by selector, for messages a person can read.
ERRORS = {sel(s).hex(): s for s in [
    "NotOwner(address)", "NotPublisher(address)", "RegistryFrozen()", "ReleaseStillOpen(uint32)",
    "ReleaseNotOpen(uint32,uint32)", "RecordCountMismatch(uint32,uint32)", "EmptyBatch()", "InvalidLiteral(string)",
    "SchemaAlreadyRegistered(bytes32)", "RecordTypeAlreadyRegistered(bytes32)",
    "CanonicalizationAlreadyRegistered(bytes32)", "UnknownSchema(bytes32)", "UnknownRecordType(bytes32)",
    "UnknownCanonicalization(bytes32)", "InvalidHash(uint16,bytes32)", "InvalidCid(bytes)", "NoStorageLocation()",
    "LabelTooLong(uint256)", "InvalidSubject()", "InvalidEffectiveAt(uint64)",
    "RecordTypeMismatch(bytes32,bytes32,bytes32)", "VersionMismatch(bytes32,uint32,uint32)",
    "UnchangedRecord(bytes32)", "UnknownSubject(bytes32)", "PublisherUnchanged(address,bool)", "InvalidAddress(address)",
]}


def explain_revert(data: str) -> str:
    if not data or len(data) < 10:
        return "reverted without a reason"
    s = ERRORS.get(data[2:10])
    return f"{s} {data[10:][:256]}" if s else f"reverted with {data[:138]}"


# Registry reads.
def r_uint(rpc: Rpc, reg: str, sig: str, block="latest") -> int:
    return decode(["uint256"], rpc.call(reg, hx(sel(sig)), block=block))[0]


def r_owner(rpc: Rpc, reg: str, block="latest") -> str:
    return checksum(decode(["address"], rpc.call(reg, hx(sel("owner()")), block=block))[0])


def r_is_publisher(rpc: Rpc, reg: str, who: str, block="latest") -> bool:
    return decode(["bool"], rpc.call(reg, call_data("isPublisher(address)", ["address"], [who]), block=block))[0]


def r_release(rpc: Rpc, reg: str, release_id: int, block="latest"):
    return decode([RELEASE_T], rpc.call(reg, call_data("getRelease(uint32)", ["uint32"], [release_id]), block=block))[0]


def r_subjects(rpc: Rpc, reg: str, block="latest") -> list[str]:
    """Every subject ID the registry holds, in the order they were first published."""
    n = r_uint(rpc, reg, "subjectCount()", block)
    out = []
    while len(out) < n:
        page = decode(["bytes32[]"], rpc.call(reg, call_data("subjects(uint256,uint256)", ["uint256", "uint256"],
                                                             [len(out), 500]), block=block))[0]
        if not page:
            break
        out += [hx(x) for x in page]
    return out


def r_listed(rpc: Rpc, reg: str, count_sig: str, at_sig: str, block="latest") -> list[str]:
    n = r_uint(rpc, reg, count_sig, block)
    return [hx(decode(["bytes32"], rpc.call(reg, call_data(at_sig, ["uint256"], [i]), block=block))[0])
            for i in range(n)]
