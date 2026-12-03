"""The check of an RSA signature, against what openssl signs, and against blocks that are almost right."""

import hashlib
import random
import unittest

from authority import folder, openssl, read

from chain import der, signature
from chain.certificate import Algorithm, PublicKey

MESSAGE = b"Bring ants.\n"
SHA256 = bytes.fromhex("0609608648016503040201")


def algorithm(identifier: str, parameters: bytes = signature.NOTHING) -> Algorithm:
    return Algorithm(identifier, parameters, b"")


WITH_SHA256 = algorithm("1.2.840.113549.1.1.11")


def raw(block: bytes) -> bytes:
    """Raises a block to the private exponent of the server, which is a decryption without padding."""
    path = folder() / "party.key"
    return openssl("pkeyutl", "-decrypt", "-inkey", path, "-pkeyopt", "rsa_padding_mode:none", data=block)


def information(digest: bytes, *parts: bytes) -> bytes:
    return der.encode(der.SEQUENCE, der.encode(der.SEQUENCE, *parts), der.encode(der.OCTET_STRING, digest))


class Signatures(unittest.TestCase):
    def setUp(self) -> None:
        self.key = read("party").key

    def test_signatures_of_openssl(self) -> None:
        """What openssl signs with SHA-256, SHA-384 and SHA-512 is right, and wrong for another message or key."""
        for size, identifier in (
            (256, "1.2.840.113549.1.1.11"),
            (384, "1.2.840.113549.1.1.12"),
            (512, "1.2.840.113549.1.1.13"),
        ):
            with self.subTest(size):
                signed = openssl("dgst", f"-sha{size}", "-sign", folder() / "party.key", data=MESSAGE)
                kind = algorithm(identifier)
                self.assertIsNone(signature.unsuitable(kind, self.key))
                self.assertTrue(signature.is_valid(MESSAGE, signed, kind, self.key))
                self.assertFalse(signature.is_valid(MESSAGE + b" ", signed, kind, self.key))
                self.assertFalse(signature.is_valid(MESSAGE, signed, kind, read("kitchen").key))

    def test_blocks_that_are_almost_right(self) -> None:
        """Only one block is right. A check that skips the padding, or what comes after the digest, accepts others."""
        digest = hashlib.sha256(MESSAGE).digest()
        right = information(digest, SHA256, signature.NOTHING)

        def block(start: bytes, fill: int, end: bytes) -> bytes:
            return start + bytes([fill]) * (256 - len(start) - len(end) - 1) + b"\x00" + end

        self.assertTrue(signature.is_valid(MESSAGE, raw(block(b"\x00\x01", 0xFF, right)), WITH_SHA256, self.key))
        short = b"\x00\x01" + b"\xff" * 8 + b"\x00" + right
        wrong = {
            "something after the digest": short + b"\x00" * (256 - len(short)),
            "the padding of an encryption": block(b"\x00\x02", 0xFF, right),
            "another filling": block(b"\x00\x01", 0xFE, right),
            "no parameters, where there is a NULL": block(b"\x00\x01", 0xFF, information(digest, SHA256)),
            "something in the parameters": block(
                b"\x00\x01", 0xFF, information(digest, SHA256, der.encode(der.OCTET_STRING, b"party"))
            ),
            "the name of another digest": block(
                b"\x00\x01", 0xFF, information(digest, SHA256[:-1] + b"\x02", signature.NOTHING)
            ),
            "the digest alone": block(b"\x00\x01", 0xFF, digest),
        }
        for what, data in wrong.items():
            with self.subTest(what):
                self.assertFalse(signature.is_valid(MESSAGE, raw(data), WITH_SHA256, self.key))

    def test_the_number_of_a_signature(self) -> None:
        """A signature has the size of n and is below it: s + n has the same power, and is another signature."""
        signed = openssl("dgst", "-sha256", "-sign", folder() / "party.key", data=MESSAGE)
        more = int.from_bytes(signed) + self.key.n
        for other in (b"", signed[:-1], b"\x00" + signed, more.to_bytes(257), b"\x00" * 256, self.key.n.to_bytes(256)):
            self.assertFalse(signature.is_valid(MESSAGE, other, WITH_SHA256, self.key))
        for number in random.Random(140).sample(range(256), 32):
            changed = signed[:number] + bytes([signed[number] ^ 1]) + signed[number + 1 :]
            self.assertFalse(signature.is_valid(MESSAGE, changed, WITH_SHA256, self.key))

    def test_keys_and_algorithms_that_are_not_used(self) -> None:
        """A weak key, or an algorithm that is not known, is refused before any calculation."""
        big = 1 << 2047 | 1
        for identifier, parameters, key, why in (
            ("1.2.840.113549.1.1.5", signature.NOTHING, self.key, "sha1"),
            ("1.2.840.113549.1.1.10", signature.NOTHING, self.key, "rsassaPss"),
            ("1.2.3", signature.NOTHING, self.key, "1.2.3"),
            ("1.2.840.113549.1.1.11", der.encode(der.OCTET_STRING, b"x"), self.key, "parameters"),
            ("1.2.840.113549.1.1.11", b"", PublicKey("ecPublicKey", 0, 0), "ecPublicKey"),
            ("1.2.840.113549.1.1.11", b"", PublicKey("rsaEncryption", big >> 1, 65537), "2047 bits"),
            ("1.2.840.113549.1.1.11", b"", PublicKey("rsaEncryption", 1 << 9000, 65537), "9001 bits"),
            ("1.2.840.113549.1.1.11", b"", PublicKey("rsaEncryption", big, 1), "e = 1"),
            ("1.2.840.113549.1.1.11", b"", PublicKey("rsaEncryption", big, 65536), "e = 65536"),
            ("1.2.840.113549.1.1.11", b"", PublicKey("rsaEncryption", big, (1 << 40) + 1), "e = "),
        ):
            with self.subTest(why):
                self.assertIn(why, signature.unsuitable(algorithm(identifier, parameters), key) or "")


if __name__ == "__main__":
    unittest.main()
