"""UnixFS CIDs as the 6529 IPFS add endpoint makes them (cid-version=1, raw-leaves=true, chunker=size-1048576):
a file up to 1 MiB is a raw CIDv1 of its bytes; a larger file is a dag-pb root over raw 1 MiB leaves; a folder is
a dag-pb directory node whose links name each entry, sorted by name. A byte copy of museum-b3r6/unixfs.py; the
pin script of museum-b3r6-chain (pin_r6.py) checks each CID computed here against the CID the node returns, so a
difference stops the pin."""
from __future__ import annotations

import base64
import hashlib

CHUNK = 1 << 20


def varint(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def field(num: int, wire: int, payload: bytes | int) -> bytes:
    key = varint((num << 3) | wire)
    if wire == 0:
        return key + varint(payload)
    return key + varint(len(payload)) + payload


def cid_text(cid: bytes) -> str:
    return "b" + base64.b32encode(cid).decode().lower().rstrip("=")


def raw_cid(data: bytes) -> bytes:
    return b"\x01\x55\x12\x20" + hashlib.sha256(data).digest()


def pb_cid(node: bytes) -> bytes:
    return b"\x01\x70\x12\x20" + hashlib.sha256(node).digest()


def pb_link(cid: bytes, name: str, tsize: int) -> bytes:
    return field(1, 2, cid) + field(2, 2, name.encode()) + field(3, 0, tsize)


def pb_node(links: list[bytes], data: bytes) -> bytes:
    return b"".join(field(2, 2, l) for l in links) + field(1, 2, data)


def file_node(data: bytes) -> tuple[bytes, int]:
    """(CID, cumulative size) of a file."""
    if len(data) <= CHUNK:
        return raw_cid(data), len(data)
    leaves = [data[i:i + CHUNK] for i in range(0, len(data), CHUNK)]
    links = [pb_link(raw_cid(l), "", len(l)) for l in leaves]
    ufs = field(1, 0, 2) + field(3, 0, len(data)) + b"".join(field(4, 0, len(l)) for l in leaves)
    node = pb_node(links, ufs)
    return pb_cid(node), len(node) + len(data)


def dir_node(entries: dict) -> tuple[bytes, int]:
    """(CID, cumulative size) of a folder. `entries` maps a name to bytes (a file) or to a dict (a folder)."""
    links, total = [], 0
    for name in sorted(entries, key=lambda n: n.encode()):
        v = entries[name]
        cid, size = dir_node(v) if isinstance(v, dict) else file_node(v)
        links.append(pb_link(cid, name, size))
        total += size
    node = pb_node(links, b"\x08\x01")
    return pb_cid(node), len(node) + total


def tree_of(files: dict) -> dict:
    """{relative path: bytes} as nested folders."""
    root: dict = {}
    for path, data in files.items():
        parts = path.split("/")
        d = root
        for p in parts[:-1]:
            d = d.setdefault(p, {})
        d[parts[-1]] = data
    return root


def folder_cid(files: dict) -> str:
    return cid_text(dir_node(tree_of(files))[0])
