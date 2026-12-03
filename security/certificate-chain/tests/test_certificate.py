"""The fields of a certificate: the same as openssl shows, and bytes that are not a certificate."""

import random
import re
import unittest
from datetime import UTC, datetime
from ipaddress import ip_address

from authority import folder, issue, openssl, read

from chain.certificate import AlternativeNames, Certificate, Constraints, RevocationList, blocks, revocation_lists
from chain.der import Malformed

DATES = datetime(2026, 1, 1, tzinfo=UTC), datetime(2036, 1, 1, tzinfo=UTC)


class Fields(unittest.TestCase):
    def test_the_same_fields_as_openssl(self) -> None:
        """Serial number, names, dates and n of every certificate that the scripts made."""
        files = sorted(folder().glob("*.crt"))
        for path in files:
            with self.subTest(path.name):
                certificate = read(path.stem)
                shown = openssl(
                    *("x509", "-in", path, "-noout", "-serial", "-subject", "-issuer", "-modulus"),
                    *("-startdate", "-enddate", "-dateopt", "iso_8601"),
                ).decode()
                fields = dict(line.split("=", 1) for line in shown.splitlines())
                self.assertEqual(int(fields["serial"], 16), certificate.serial)
                self.assertEqual(fields["subject"], str(certificate.subject))
                self.assertEqual(fields["issuer"], str(certificate.issuer))
                if certificate.key.is_rsa:
                    self.assertEqual(int(fields["Modulus"], 16), certificate.key.n)
                self.assertEqual(fields["notBefore"], f"{certificate.valid_from:%Y-%m-%d %H:%M:%SZ}")
                self.assertEqual(fields["notAfter"], f"{certificate.valid_until:%Y-%m-%d %H:%M:%SZ}")

    def test_the_extensions(self) -> None:
        """What the server and the intermediate may do, as openssl/extensions.cnf says."""
        party, kitchen = read("party"), read("kitchen")
        self.assertEqual(party.version, 3)
        self.assertEqual(party.constraints, Constraints(False))
        self.assertEqual(party.key_usage, {"digitalSignature"})
        self.assertEqual(party.purposes, ("serverAuth",))
        self.assertEqual(party.names, AlternativeNames(("party.test", "*.party.test"), (ip_address("127.0.0.1"),), 0))
        self.assertEqual(party.issuer_key_identifier, kitchen.key_identifier)
        self.assertEqual(kitchen.constraints, Constraints(True, 0))
        self.assertEqual(kitchen.key_usage, {"keyCertSign", "cRLSign"})
        self.assertEqual(read("unknown-critical").unknown_critical, ["2.999.1"])
        self.assertEqual(read("unknown").unknown_critical, [])

    def test_every_key_usage(self) -> None:
        """The nine uses are the nine bits, and the last one needs a second byte."""
        names = "digitalSignature nonRepudiation keyEncipherment dataEncipherment keyAgreement keyCertSign cRLSign"
        for name in [*names.split(), "encipherOnly", "decipherOnly"]:
            issue("use", "/CN=use", "other", "root", "root", DATES, f"keyUsage={name}\n")
            self.assertEqual(read("use").key_usage, {name})

    def test_other_keys_and_names(self) -> None:
        """A key that is not RSA has a name and no numbers, and names of other kinds are counted."""
        openssl("genpkey", "-algorithm", "EC", "-pkeyopt", "ec_paramgen_curve:P-256", "-out", folder() / "curve.key")
        names = "subjectAltName=URI:https://snail.test/,URI:https://party.test/,IP:::1\n"
        issue("curve", "/CN=ação/OU=Ünits", "curve", "root", "root", DATES, names)
        certificate = read("curve")
        self.assertEqual((certificate.key.algorithm, certificate.key.is_rsa), ("ecPublicKey", False))
        self.assertEqual(certificate.names, AlternativeNames((), (ip_address("::1"),), 2))

    def test_the_list_of_revoked_certificates(self) -> None:
        """The serial number of the certificate that was taken back, and only that one."""
        revoked = revocation_lists(folder() / "kitchen.crl")[0]
        self.assertEqual(revoked.serials, {read("revoked").serial})
        self.assertEqual(revoked.issuer.data, read("kitchen").subject.data)
        self.assertEqual((revoked.made, revoked.next), DATES)
        self.assertEqual(revocation_lists(folder() / "root.crl")[0].serials, set())

    def test_files(self) -> None:
        """A file may have PEM or DER, several certificates and text around them."""
        text = (folder() / "party-chain.crt").read_bytes()
        both = blocks(b"Two of them:\n" + text.replace(b"\n", b"\r\n"), "CERTIFICATE")
        self.assertEqual([Certificate(data) for data in both], [read("party"), read("kitchen")])
        self.assertEqual(blocks(both[0], "CERTIFICATE"), [both[0]])
        for wrong in (text[:-30], text.replace(b"M", b"*", 1)):
            with self.assertRaises(Malformed):
                blocks(wrong, "CERTIFICATE")


class Damage(unittest.TestCase):
    def test_no_bytes_break_the_reader(self) -> None:
        """Whatever is changed, cut or repeated, the answer is a certificate or Malformed, and never another error."""
        chance = random.Random(140)
        originals = [(Certificate, read(name).data) for name in ("party", "kitchen", "constrained")]
        originals.append((RevocationList, blocks((folder() / "kitchen.crl").read_bytes(), "X509 CRL")[0]))
        refused = 0
        for _ in range(20_000):
            kind, original = chance.choice(originals)
            data = bytearray(original)
            for _ in range(chance.randint(1, 3)):
                at = chance.randrange(len(data))
                match chance.randrange(4):
                    case 0:
                        data[at] = chance.randrange(256)
                    case 1:
                        del data[at : at + chance.randint(1, 8)]
                    case 2:
                        data[at:at] = data[at : at + chance.randint(1, 8)]
                    case 3:
                        data[at] = chance.choice((0x00, 0x01, 0x30, 0x7F, 0x80, 0x84, 0xFF))
            try:
                kind(bytes(data))
            except Malformed as error:
                refused += 1
                self.assertRegex(str(error), r"^byte \d+: ")
        self.assertGreater(refused, 5_000)

    def test_a_field_that_is_wrong(self) -> None:
        """The message says what was expected, what is there, and where."""
        data = read("party").data
        version = re.escape(bytes.fromhex("a003020102"))
        for pattern, change, why in (
            (version, "a003020103", "version"),
            (version, "a003020101", "only a certificate of version 3 has extensions"),
            (rb"\x30\x1e\x17\x0d26", "301e180d3236", "date '260101000000Z' has to be 14 digits"),
            (rb"\x06\x03\x55\x1d\x0f\x01\x01\xff", "0603551d0f010100", "does not say it"),
            (rb"\x06\x03\x55\x1d\x0f", "0603551d13", "basicConstraints is there twice"),
            (rb"\x82\x0aparty.test", "870a70617274792e74657374", "4 or 16 bytes"),
        ):
            with self.subTest(why), self.assertRaisesRegex(Malformed, why):
                self.assertRegex(data, pattern)
                Certificate(re.sub(pattern, bytes.fromhex(change), data, count=1))
        sha256, sha384 = bytes.fromhex("2a864886f70d01010b"), bytes.fromhex("2a864886f70d01010c")
        self.assertEqual(data.count(sha256), 2)
        with self.assertRaisesRegex(Malformed, "is not the one of the signature"):
            Certificate(data.replace(sha256, sha384, 1))
        longer = (len(data) - 4 + 2).to_bytes(2)
        with self.assertRaisesRegex(Malformed, "the certificate"):
            Certificate(data[:2] + longer + data[4:] + b"\x05\x00")
        with self.assertRaisesRegex(Malformed, "at most"):
            Certificate(data + bytes(1 << 16))
        with self.assertRaisesRegex(Malformed, "after the end"):
            Certificate(data + b"\x00")


if __name__ == "__main__":
    unittest.main()
