"""The fields of a certificate and of a list of revoked certificates (RFC 5280, sections 4 and 5)."""

import base64
import binascii
import re
from collections.abc import Callable
from datetime import datetime
from functools import cached_property
from ipaddress import IPv4Address, IPv6Address, ip_address
from pathlib import Path
from typing import NamedTuple

from chain import der
from chain.der import Element, Malformed, Reader

OBJECTS = {
    "1.2.840.113549.1.1.1": "rsaEncryption",
    "1.2.840.113549.1.1.5": "sha1WithRSAEncryption",
    "1.2.840.113549.1.1.10": "rsassaPss",
    "1.2.840.113549.1.1.11": "sha256WithRSAEncryption",
    "1.2.840.113549.1.1.12": "sha384WithRSAEncryption",
    "1.2.840.113549.1.1.13": "sha512WithRSAEncryption",
    "1.2.840.10045.2.1": "ecPublicKey",
    "1.2.840.10045.4.3.2": "ecdsaWithSHA256",
    "1.2.840.10045.4.3.3": "ecdsaWithSHA384",
    "1.3.101.112": "Ed25519",
    "2.5.4.3": "CN",
    "2.5.4.6": "C",
    "2.5.4.7": "L",
    "2.5.4.8": "ST",
    "2.5.4.10": "O",
    "2.5.4.11": "OU",
    "2.5.29.14": "subjectKeyIdentifier",
    "2.5.29.15": "keyUsage",
    "2.5.29.17": "subjectAltName",
    "2.5.29.19": "basicConstraints",
    "2.5.29.20": "cRLNumber",
    "2.5.29.27": "deltaCRLIndicator",
    "2.5.29.28": "issuingDistributionPoint",
    "2.5.29.30": "nameConstraints",
    "2.5.29.31": "cRLDistributionPoints",
    "2.5.29.32": "certificatePolicies",
    "2.5.29.35": "authorityKeyIdentifier",
    "2.5.29.36": "policyConstraints",
    "2.5.29.37": "extendedKeyUsage",
    "2.5.29.54": "inhibitAnyPolicy",
    "1.3.6.1.5.5.7.1.1": "authorityInfoAccess",
    "1.3.6.1.5.5.7.3.1": "serverAuth",
    "1.3.6.1.5.5.7.3.2": "clientAuth",
}
KEY_USES = (
    "digitalSignature",
    "nonRepudiation",
    "keyEncipherment",
    "dataEncipherment",
    "keyAgreement",
    "keyCertSign",
    "cRLSign",
    "encipherOnly",
    "decipherOnly",
)


def called(identifier: str) -> str:
    """The name of an object identifier, or its numbers when it has none here."""
    return OBJECTS.get(identifier, identifier)


class Algorithm(NamedTuple):
    identifier: str
    parameters: bytes  # empty when there are none
    data: bytes


class Name(NamedTuple):
    """Who a certificate is about, or who signed it: attributes such as O=Anthill and CN=Anthill Root, in order."""

    attributes: tuple[tuple[str, str], ...]
    data: bytes

    def __str__(self) -> str:
        return ", ".join(f"{called(kind)}={value}" for kind, value in self.attributes) or "(empty)"


class PublicKey(NamedTuple):
    """An RSA key has n and e. Of the other kinds, only the name of the algorithm is read, and both are zero."""

    algorithm: str
    n: int
    e: int

    @property
    def is_rsa(self) -> bool:
        return self.n > 0


class Extension(NamedTuple):
    identifier: str
    critical: bool
    value: Element  # an OCTET STRING, whose content is another piece of DER

    def inside(self) -> Reader:
        return self.value.inside()


class Constraints(NamedTuple):
    """If the subject is an authority, and how many intermediate authorities may come under it (None is any number)."""

    authority: bool = False
    path_length: int | None = None


class Signed:
    """What a certificate and a list have in common: something signed, the algorithm and the signature."""

    def __init__(self, data: bytes, what: str) -> None:
        if len(data) > der.LONGEST:
            raise Malformed(f"{what} has {len(data)} bytes, and at most {der.LONGEST} are read here")
        self.data = data
        file = Reader(data)
        outside = file.expect(der.SEQUENCE, what).inside()
        file.end(what)
        self.signed = outside.expect(der.SEQUENCE, "the signed part")
        self.algorithm = read_algorithm(outside, "the algorithm of the signature")
        signature = outside.expect(der.BIT_STRING, "the signature")
        outside.end(what)
        self.signature, unused = der.bits(signature)
        if unused:
            raise signature.wrong("a signature is made of whole bytes")
        self.fields = self.signed.inside()

    def check_algorithm(self, inside: Algorithm) -> None:
        """The algorithm is written twice, and only one of them is signed, so both have to be the same."""
        if inside.data != self.algorithm.data:
            raise self.signed.wrong("the algorithm inside of the signed part is not the one of the signature")


class Certificate(Signed):
    def __init__(self, data: bytes) -> None:
        super().__init__(data, "the certificate")
        fields = self.fields
        self.version = read_version(fields)
        self.serial = der.integer(fields.expect(der.INTEGER, "the serial number"))
        self.check_algorithm(read_algorithm(fields, "the algorithm inside of the signed part"))
        self.issuer = read_name(fields, "the issuer")
        validity = fields.expect(der.SEQUENCE, "the validity").inside()
        self.valid_from, self.valid_until = der.time(validity.take()), der.time(validity.take())
        validity.end("the validity")
        self.subject = read_name(fields, "the subject")
        self.key = read_key(fields)
        for tag in (0x81, 0x82):  # identifiers of the issuer and of the subject, which nobody uses any more
            if fields.optional(tag) and self.version == 1:
                raise self.signed.wrong("a certificate of version 1 has no unique identifiers")
        self.extensions = read_extensions(fields.optional(0xA3))
        if self.extensions and self.version != 3:
            raise self.signed.wrong("only a certificate of version 3 has extensions")
        fields.end("the signed part")
        # Read now, so that a malformed extension is found even if nobody asks for it.
        self.constraints = self.read("basicConstraints", read_constraints)
        self.key_usage = self.read("keyUsage", read_key_usage)
        self.purposes = self.read("extendedKeyUsage", read_purposes)
        self.names = self.read("subjectAltName", read_alternative_names)
        self.key_identifier = self.read("subjectKeyIdentifier", read_key_identifier)
        self.issuer_key_identifier = self.read("authorityKeyIdentifier", read_issuer_key_identifier)

    def read[T](self, name: str, reader: Callable[[Reader], T]) -> T | None:
        return read_value(self.extensions, name, reader)

    @cached_property
    def unknown_critical(self) -> list[str]:
        """Critical extensions that are not read above. Whoever wrote them wants to be understood or refused."""
        known = {
            "basicConstraints",
            "keyUsage",
            "extendedKeyUsage",
            "subjectAltName",
            "subjectKeyIdentifier",
            "authorityKeyIdentifier",
        }
        return [name for name, extension in self.extensions.items() if extension.critical and name not in known]

    @property
    def signs_itself(self) -> bool:
        """The issuer is the subject. It is the sign of a root, and nobody else says that the certificate is right."""
        return self.issuer.data == self.subject.data

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Certificate) and self.data == other.data

    def __hash__(self) -> int:
        return hash(self.data)


class AlternativeNames(NamedTuple):
    hosts: tuple[str, ...]
    addresses: tuple[IPv4Address | IPv6Address, ...]
    others: int  # e-mail addresses, URIs and the rest, which are not used here


class RevocationList(Signed):
    """The serial numbers that an authority gave and takes back, with a date for the next list."""

    def __init__(self, data: bytes) -> None:
        super().__init__(data, "the list")
        fields = self.fields
        version = fields.optional(der.INTEGER)
        if version is not None and der.integer(version) != 1:
            raise version.wrong("the version of a list, when it is there, is 1, which means version 2")
        self.check_algorithm(read_algorithm(fields, "the algorithm inside of the signed part"))
        self.issuer = read_name(fields, "the issuer")
        self.made = der.time(fields.take())
        self.next: datetime | None = None
        if fields.more() and fields.data[fields.at] in (der.UTC_TIME, der.GENERALIZED_TIME):
            self.next = der.time(fields.take())
        self.serials: set[int] = set()
        self.unknown_critical: list[str] = []
        entries = fields.optional(der.SEQUENCE)
        reader = entries.inside() if entries else Reader(b"")
        while reader.more():
            entry = reader.expect(der.SEQUENCE, "an entry of the list").inside()
            self.serials.add(der.integer(entry.expect(der.INTEGER, "the serial number")))
            der.time(entry.take())
            if extensions := entry.optional(der.SEQUENCE):
                self.note_unknown(read_extension_list(extensions), {"2.5.29.21"})  # the reason
            entry.end("the entry")
        self.extensions = read_extensions(fields.optional(0xA0))
        fields.end("the signed part")
        self.note_unknown(self.extensions, {"cRLNumber", "authorityKeyIdentifier"})
        self.issuer_key_identifier = read_value(self.extensions, "authorityKeyIdentifier", read_issuer_key_identifier)

    def note_unknown(self, extensions: dict[str, Extension], known: set[str]) -> None:
        self.unknown_critical += [name for name, found in extensions.items() if found.critical and name not in known]


def read_algorithm(fields: Reader, what: str) -> Algorithm:
    element = fields.expect(der.SEQUENCE, what)
    inside = element.inside()
    identifier = der.oid(inside.expect(der.OBJECT, what))
    parameters = inside.take().data if inside.more() else b""
    inside.end(what)
    return Algorithm(identifier, parameters, element.data)


def read_version(fields: Reader) -> int:
    outside = fields.optional(0xA0)
    if outside is None:
        return 1
    inside = outside.inside()
    version = der.integer(inside.expect(der.INTEGER, "the version"))
    inside.end("the version")
    if version not in (1, 2):
        raise outside.wrong(f"the version is written as 1 (version 2) or 2 (version 3), and not as {version}")
    return version + 1


def read_name(fields: Reader, what: str) -> Name:
    element = fields.expect(der.SEQUENCE, what)
    attributes = []
    parts = element.inside()
    while parts.more():
        part = parts.expect(der.SET, f"a part of {what}").inside()
        while part.more():
            attribute = part.expect(der.SEQUENCE, f"an attribute of {what}").inside()
            kind = der.oid(attribute.expect(der.OBJECT, f"the kind of an attribute of {what}"))
            attributes.append((kind, der.text(attribute.take())))
            attribute.end(f"an attribute of {what}")
    return Name(tuple(attributes), element.data)


def read_key(fields: Reader) -> PublicKey:
    information = fields.expect(der.SEQUENCE, "the public key").inside()
    algorithm = read_algorithm(information, "the algorithm of the public key")
    key = information.expect(der.BIT_STRING, "the bits of the public key")
    information.end("the public key")
    if called(algorithm.identifier) != "rsaEncryption":
        return PublicKey(called(algorithm.identifier), 0, 0)
    content, _ = der.bits(key)
    outside = Reader(content, key.start + key.header + 1)
    numbers = outside.expect(der.SEQUENCE, "the RSA key").inside()
    outside.end("the RSA key")
    n = der.integer(numbers.expect(der.INTEGER, "n"))
    e = der.integer(numbers.expect(der.INTEGER, "e"))
    numbers.end("the RSA key")
    if n <= 0 or e <= 0:
        raise key.wrong("n and e have to be positive")
    return PublicKey("rsaEncryption", n, e)


def read_extensions(element: Element | None) -> dict[str, Extension]:
    """The extensions, by name. They are inside of an element with the tag [3] in a certificate, and [0] in a list."""
    if element is None:
        return {}
    inside = element.inside()
    extensions = read_extension_list(inside.expect(der.SEQUENCE, "the list of extensions"))
    inside.end("the list of extensions")
    return extensions


def read_extension_list(element: Element) -> dict[str, Extension]:
    extensions: dict[str, Extension] = {}
    reader = element.inside()
    while reader.more():
        outside = reader.expect(der.SEQUENCE, "an extension")
        inside = outside.inside()
        identifier = der.oid(inside.expect(der.OBJECT, "the identifier of an extension"))
        critical = inside.optional(der.BOOLEAN)
        if critical is not None and not der.boolean(critical):
            raise critical.wrong("an extension that is not critical does not say it, as DER leaves out what is usual")
        value = inside.expect(der.OCTET_STRING, f"the value of {called(identifier)}")
        inside.end(called(identifier))
        if called(identifier) in extensions:
            raise outside.wrong(f"{called(identifier)} is there twice")
        extensions[called(identifier)] = Extension(identifier, critical is not None, value)
    if not extensions:
        raise element.wrong("the list of extensions is empty")
    return extensions


def read_value[T](extensions: dict[str, Extension], name: str, reader: Callable[[Reader], T]) -> T | None:
    if name not in extensions:
        return None
    inside = extensions[name].inside()
    value = reader(inside)
    inside.end(name)
    return value


def read_constraints(value: Reader) -> Constraints:
    element = value.expect(der.SEQUENCE, "basicConstraints")
    inside = element.inside()
    authority = inside.optional(der.BOOLEAN)
    if authority is not None and not der.boolean(authority):
        raise authority.wrong("who is not an authority does not say it, as DER leaves out what is usual")
    limit = inside.optional(der.INTEGER)
    inside.end("basicConstraints")
    if limit is None:
        return Constraints(authority is not None)
    if authority is None or der.integer(limit) < 0:
        raise limit.wrong("the length of the path is for an authority, and goes from 0 up")
    return Constraints(True, der.integer(limit))


def read_key_usage(value: Reader) -> frozenset[str]:
    element = value.expect(der.BIT_STRING, "keyUsage")
    content, unused = der.bits(element)
    count = 8 * len(content) - unused
    uses = {name for bit, name in enumerate(KEY_USES[:count]) if content[bit // 8] & 0x80 >> bit % 8}
    if not uses:
        raise element.wrong("keyUsage has to allow something")
    return frozenset(uses)


def read_purposes(value: Reader) -> tuple[str, ...]:
    element = value.expect(der.SEQUENCE, "extendedKeyUsage")
    inside, purposes = element.inside(), []
    while inside.more():
        purposes.append(called(der.oid(inside.expect(der.OBJECT, "a purpose"))))
    if not purposes:
        raise element.wrong("extendedKeyUsage has to allow something")
    return tuple(purposes)


def read_alternative_names(value: Reader) -> AlternativeNames:
    element = value.expect(der.SEQUENCE, "subjectAltName")
    inside, hosts, addresses, others = element.inside(), [], [], 0
    while inside.more():
        name = inside.take()
        if name.tag == 0x82:
            if not re.fullmatch(rb"[!-~]+", name.content):
                raise name.wrong("the name of a host has only letters, digits and signs of ASCII")
            hosts.append(name.content.decode("ascii"))
        elif name.tag == 0x87:
            if len(name.content) not in (4, 16):
                raise name.wrong("an IP address has 4 or 16 bytes")
            addresses.append(ip_address(name.content))
        else:
            others += 1
    if not (hosts or addresses or others):
        raise element.wrong("subjectAltName has to have a name")
    return AlternativeNames(tuple(hosts), tuple(addresses), others)


def read_key_identifier(value: Reader) -> bytes:
    return value.expect(der.OCTET_STRING, "subjectKeyIdentifier").content


def read_issuer_key_identifier(value: Reader) -> bytes | None:
    """The identifier of the key. The extension may also have the issuer and the serial number of its certificate."""
    inside = value.expect(der.SEQUENCE, "authorityKeyIdentifier").inside()
    identifier = inside.optional(0x80)
    for tag in (0xA1, 0x82):
        inside.optional(tag)
    inside.end("authorityKeyIdentifier")
    return identifier.content if identifier else None


def blocks(data: bytes, label: str) -> list[bytes]:
    """The DER of each block of a PEM file with this label, such as CERTIFICATE. A file with DER has one."""
    if data[:1] == b"\x30":
        return [data]
    found = []
    begin, end = f"-----BEGIN {label}-----".encode(), f"-----END {label}-----".encode()
    for part in data.split(begin)[1:]:
        content, mark, _ = part.partition(end)
        if not mark:
            raise Malformed(f"a block of {label} does not end")
        try:
            found.append(base64.b64decode(b"".join(content.split()), validate=True))
        except binascii.Error as error:
            raise Malformed(f"a block of {label} is not base64: {error}") from None
    return found


def read_file[T](path: Path, label: str, kind: Callable[[bytes], T]) -> list[T]:
    try:
        found = [kind(block) for block in blocks(path.read_bytes(), label)]
    except Malformed as error:
        raise Malformed(f"{path}: {error}") from None
    if not found:
        raise Malformed(f"{path}: there is no {label} in this file")
    return found


def certificates(path: Path) -> list[Certificate]:
    """The certificates of a file, PEM or DER, in order."""
    return read_file(path, "CERTIFICATE", Certificate)


def revocation_lists(path: Path) -> list[RevocationList]:
    return read_file(path, "X509 CRL", RevocationList)
