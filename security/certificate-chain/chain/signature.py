"""Checks an RSA signature, the kind called RSASSA-PKCS1-v1_5 (RFC 8017, section 8.2.2).

Who signs takes the digest of the message, fills it up to the size of n, and raises it to the private exponent d. Anybody
raises the signature to the public exponent e and gets the same block back. Here the block is made again from the message
and compared whole: a check that reads the digest out of the block has to know what may be around it, and some that did
not look at everything could be deceived.
"""

import hashlib

from discrete.modular import power

from chain import der
from chain.certificate import Algorithm, PublicKey, called

# The object identifier of each digest, in DER, and the algorithm of hashlib.
DIGESTS = {
    "sha256WithRSAEncryption": (bytes.fromhex("0609608648016503040201"), "sha256"),
    "sha384WithRSAEncryption": (bytes.fromhex("0609608648016503040202"), "sha384"),
    "sha512WithRSAEncryption": (bytes.fromhex("0609608648016503040203"), "sha512"),
}
SMALLEST, LARGEST = 2048, 8192  # bits of n: less can be factored one day, and more takes long to check
NOTHING = der.encode(der.NULL)


def unsuitable(algorithm: Algorithm, key: PublicKey) -> str | None:
    """Why a signature with this algorithm and key is not even checked, or None."""
    name = called(algorithm.identifier)
    if name not in DIGESTS:
        return f"signatures with {name} are not accepted"
    if algorithm.parameters not in (b"", NOTHING):
        return f"{name} has no parameters, and there are some"
    return weak(key)


def weak(key: PublicKey) -> str | None:
    """Why the signatures of this key are not accepted, or None."""
    if not key.is_rsa:
        return f"a key of the kind {key.algorithm} signed it, and only RSA is checked here"
    size = key.n.bit_length()
    if not SMALLEST <= size <= LARGEST:
        return f"an RSA key of {size} bits is not accepted, only from {SMALLEST} to {LARGEST}"
    if key.e < 3 or key.e % 2 == 0 or key.e.bit_length() > 32:
        return f"an RSA key with e = {key.e} is not accepted"
    return None


def padded(message: bytes, algorithm: Algorithm, size: int) -> bytes:
    """The block that was signed: 00 01 ff ... ff 00, and then the digest with the name of its algorithm, in DER."""
    identifier, digest = DIGESTS[called(algorithm.identifier)]
    information = der.encode(
        der.SEQUENCE,
        der.encode(der.SEQUENCE, identifier, NOTHING),
        der.encode(der.OCTET_STRING, hashlib.new(digest, message).digest()),
    )
    return b"\x00\x01" + b"\xff" * (size - len(information) - 3) + b"\x00" + information


def is_valid(message: bytes, signature: bytes, algorithm: Algorithm, key: PublicKey) -> bool:
    """If the owner of the key signed this message. Call unsuitable() first."""
    size = (key.n.bit_length() + 7) // 8
    number = int.from_bytes(signature)
    if len(signature) != size or number >= key.n:
        return False
    return power(number, key.e, key.n).to_bytes(size) == padded(message, algorithm, size)
