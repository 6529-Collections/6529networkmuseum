"""Recover the signer of an EIP-191 ``personal_sign`` message.

The Museum checks donor-signed instruments with this module so that the
signature can be reproduced from the retained message bytes alone, without a
network call or a dependency beyond the pinned Keccak implementation.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re

from Crypto.Hash import keccak

# secp256k1 domain parameters (SEC 2, version 2.0, section 2.4.1).
P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)
SIGNATURE = re.compile(r"^0x[0-9a-f]{130}$")


class SignatureError(ValueError):
    """Raised when a signature is malformed or does not recover a key."""


def keccak256(data: bytes) -> bytes:
    digest = keccak.new(digest_bits=256)
    digest.update(data)
    return digest.digest()


def personal_sign_digest(message: bytes) -> bytes:
    """Return the EIP-191 version 0x45 digest that a wallet signs."""
    prefix = b"\x19Ethereum Signed Message:\n" + str(len(message)).encode("ascii")
    return keccak256(prefix + message)


def _add(a: tuple[int, int] | None, b: tuple[int, int] | None) -> tuple[int, int] | None:
    if a is None:
        return b
    if b is None:
        return a
    if a[0] == b[0] and (a[1] + b[1]) % P == 0:
        return None
    if a == b:
        slope = (3 * a[0] * a[0]) * pow(2 * a[1], -1, P) % P
    else:
        slope = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (slope * slope - a[0] - b[0]) % P
    return x, (slope * (a[0] - x) - a[1]) % P


def _multiply(scalar: int, point: tuple[int, int] | None) -> tuple[int, int] | None:
    result = None
    addend = point
    while scalar:
        if scalar & 1:
            result = _add(result, addend)
        addend = _add(addend, addend)
        scalar >>= 1
    return result


def recover_address(message: bytes, signature: str) -> str:
    """Return the lowercase address that signed ``message`` with ``signature``.

    Only canonical 65-byte signatures are accepted: ``r`` in range, low ``s``
    (EIP-2), and a recovery byte of 27/28 or 0/1.
    """
    if not isinstance(signature, str) or not SIGNATURE.fullmatch(signature):
        raise SignatureError("signature must be 0x followed by 130 lowercase hexadecimal characters")
    raw = bytes.fromhex(signature[2:])
    r = int.from_bytes(raw[:32], "big")
    s = int.from_bytes(raw[32:64], "big")
    v = raw[64]
    recovery = v - 27 if v >= 27 else v
    if recovery not in (0, 1):
        raise SignatureError("signature recovery byte must be 27, 28, 0 or 1")
    if not 1 <= r < N:
        raise SignatureError("signature r is out of range")
    if not 1 <= s <= N // 2:
        raise SignatureError("signature s must be in the lower half of the curve order")
    alpha = (pow(r, 3, P) + 7) % P
    beta = pow(alpha, (P + 1) // 4, P)
    if beta * beta % P != alpha:
        raise SignatureError("signature r is not the x coordinate of a curve point")
    y = beta if beta % 2 == recovery else P - beta
    e = int.from_bytes(personal_sign_digest(message), "big")
    r_inverse = pow(r, -1, N)
    point = _add(_multiply(s * r_inverse % N, (r, y)), _multiply((-e * r_inverse) % N, G))
    if point is None:
        raise SignatureError("signature recovers the point at infinity")
    public_key = point[0].to_bytes(32, "big") + point[1].to_bytes(32, "big")
    return "0x" + keccak256(public_key)[-20:].hex()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print the address that signed a message file with EIP-191 personal_sign.")
    parser.add_argument("message_file", type=Path, help="file holding the exact signed bytes")
    parser.add_argument("signature", help="0x-prefixed 65-byte signature")
    args = parser.parse_args(argv)
    print(recover_address(args.message_file.read_bytes(), args.signature.lower()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
