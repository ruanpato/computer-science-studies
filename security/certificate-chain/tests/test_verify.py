"""The verdicts: every case, every bit of a certificate, names of hosts, and 150 random chains, with openssl beside them."""

import random
import unittest
from datetime import UTC, datetime, timedelta

from authority import folder, issue, openssl, read

from chain import cases, verify
from chain.cases import DATE
from chain.certificate import Certificate, revocation_lists
from chain.verify import Problem, Question

LONG = datetime(2026, 1, 1, tzinfo=UTC), datetime(2036, 1, 1, tzinfo=UTC)
PAST = datetime(2026, 1, 1, tzinfo=UTC), datetime(2026, 2, 1, tzinfo=UTC)
FUTURE = datetime(2035, 1, 1, tzinfo=UTC), datetime(2036, 1, 1, tzinfo=UTC)
AUTHORITY = "basicConstraints=critical,CA:true\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid\n"


def question(**others: object) -> Question:
    values: dict[str, object] = {"roots": [read("root")], "at": DATE, "others": [read("kitchen")]}
    return Question(**(values | others))  # type: ignore[arg-type]


def problems(certificate: Certificate, asked: Question) -> set[Problem]:
    return {finding.problem for finding in verify.verify(certificate, asked).problems if finding.problem}


class Verdicts(unittest.TestCase):
    def test_the_cases(self) -> None:
        """Each case has the verdict of its row, and openssl says the same, or the other thing where the row says so."""
        for case in cases.CASES:
            with self.subTest(case.name):
                verdict = cases.ask_chain(case, folder())
                accepts, found = cases.ask_openssl(cases.command(case, folder()))
                self.assertEqual({finding.problem for finding in verdict.problems}, set(case.problems))
                if case.openssl is not None:
                    self.assertEqual((accepts, verdict.accepted), (case.openssl, not case.openssl))
                    self.assertTrue(case.why)
                    continue
                self.assertEqual(accepts, verdict.accepted)
                for problem in case.problems:
                    self.assertTrue(set(problem.numbers) & set(found), f"{problem} and {found}")

    def test_openssl_has_an_option_for_the_differences(self) -> None:
        """With -auth_level 2 and -partial_chain, openssl says the same as chain."""
        by_name = {case.name: case for case in cases.CASES}
        for name, options, accepts in (
            ("sha1", ["-auth_level", "2"], False),
            ("short-key", ["-auth_level", "2"], False),
            ("trusted-intermediate", ["-partial_chain"], True),
        ):
            with self.subTest(name):
                *arguments, file = cases.command(by_name[name], folder())
                self.assertEqual(cases.ask_openssl([*arguments, *options, file])[0], accepts)

    def test_every_bit_counts(self) -> None:
        """With any one of its bits changed, a certificate is not read or not accepted."""
        data, asked = read("party").data, question()
        self.assertEqual(problems(Certificate(data), asked), set())
        for bit in range(8 * len(data)):
            changed = bytearray(data)
            changed[bit // 8] ^= 0x80 >> bit % 8
            try:
                certificate = Certificate(bytes(changed))
            except ValueError:
                continue
            self.assertNotEqual(problems(certificate, asked), set(), f"bit {bit}")

    def test_the_first_and_the_last_second(self) -> None:
        """The two dates of the validity are inside of it."""
        party, second = read("party"), timedelta(seconds=1)
        for at, expected in (
            (party.valid_from, set()),
            (party.valid_from - second, {Problem.NOT_YET}),
            (party.valid_until, set()),
            (party.valid_until + second, {Problem.EXPIRED}),
        ):
            self.assertEqual(problems(party, question(at=at)), expected)

    def test_names_of_hosts(self) -> None:
        """A star is one whole part of a name, with two or more after it, and the case of letters does not matter."""
        for name, host, same in (
            ("party.test", "PARTY.test", True),
            ("party.test", "party.test.", True),
            ("party.test", "a.party.test", False),
            ("*.party.test", "cake.party.test", True),
            ("*.Party.test", "cake.PARTY.test", True),
            ("*.party.test", "party.test", False),
            ("*.party.test", ".party.test", False),
            ("*.party.test", "big.cake.party.test", False),
            ("*.test", "party.test", False),
            ("*", "test", False),
            ("c*.party.test", "cake.party.test", False),
            ("cake.*.test", "cake.party.test", False),
        ):
            with self.subTest(name=name, host=host):
                self.assertEqual(verify.same_host(name, host), same)
        party = read("party")
        self.assertEqual(problems(party, question(host="127.0.0.1")), set())
        self.assertEqual(problems(party, question(host="127.0.0.2")), {Problem.HOST})

    def test_the_certificate_itself_is_trusted(self) -> None:
        """A root is accepted when it is one of the roots, and the same one is not when it only came along."""
        stranger = read("stranger")
        self.assertEqual(problems(stranger, question(roots=[stranger])), set())
        self.assertEqual(problems(stranger, question(others=[stranger])), {Problem.NO_ISSUER})

    def test_another_way(self) -> None:
        """One bad way does not matter when there is a good one, whatever the order of the certificates is."""
        for others in (["old-kitchen", "kitchen"], ["kitchen", "old-kitchen"], ["impostor", "kitchen"]):
            self.assertEqual(problems(read("party"), question(others=[read(name) for name in others])), set())

    def test_ways_without_end(self) -> None:
        """Two authorities that signed each other, and forty with one name and one key: there is an answer, and it is no."""
        issue("one", "/CN=One", "other", "", "", LONG, AUTHORITY)
        issue("two", "/CN=Two", "kitchen", "one", "other", LONG, AUTHORITY)
        issue("one-by-two", "/CN=One", "other", "two", "kitchen", LONG, AUTHORITY)
        circle = [read("two"), read("one-by-two")]
        verdict = verify.verify(circle[0], question(others=circle))
        self.assertEqual([finding.problem for finding in verdict.findings], [Problem.NO_ISSUER])
        self.assertIn("circles", verdict.findings[0].what)
        many = []
        for _ in range(40):
            issue("same", "/CN=One", "other", "one", "other", LONG, AUTHORITY)
            many.append(read("same"))
        verdict = verify.verify(many[0], question(others=many))
        self.assertEqual([finding.problem for finding in verdict.findings], [Problem.NO_ISSUER])
        self.assertIn("signatures", verdict.findings[0].what)

    def test_the_longest_way(self) -> None:
        """Ten certificates are accepted. With one or two more, the reason is the limit, as every signature is right."""
        keys = ("root", "kitchen", "party", "other")
        for level in range(12):
            issuer = (f"long{level - 1}", keys[(level - 1) % 4]) if level else ("", "")
            issue(f"long{level}", f"/CN=Long {level}", keys[level % 4], *issuer, LONG, AUTHORITY)
        for count, expected in ((10, []), (11, [Problem.NO_ISSUER]), (12, [Problem.NO_ISSUER])):
            with self.subTest(count):
                others = tuple(f"long{level}" for level in range(1, count - 1))
                case = cases.Case("", "", f"long{count - 1}", others, "long0")
                verdict = cases.ask_chain(case, folder())
                self.assertEqual([finding.problem for finding in verdict.problems], expected)
                self.assertEqual(len(verdict.path), 10)
                if expected:
                    self.assertIn("more than 10 certificates", verdict.problems[0].what)
                self.assertTrue(cases.ask_openssl(cases.command(case, folder()))[0])

    def test_lists_that_do_not_help(self) -> None:
        """A list of somebody else, or one that was changed, says nothing; one old list that has the certificate is enough."""
        lists = {name: revocation_lists(folder() / f"{name}.crl")[0] for name in ("kitchen", "root", "old-list")}
        party, revoked = read("party"), read("revoked")
        self.assertEqual(problems(party, question(lists=[])), {Problem.NO_LIST})
        self.assertEqual(problems(party, question(lists=[lists["old-list"], lists["kitchen"], lists["root"]])), set())
        self.assertEqual(problems(revoked, question(lists=list(lists.values()))), {Problem.REVOKED})
        late = question(lists=list(lists.values()), at=datetime(2037, 1, 1, tzinfo=UTC))
        self.assertIn(Problem.REVOKED, problems(revoked, late))
        data = lists["kitchen"].data
        changed = type(lists["kitchen"])(data[:-1] + bytes([data[-1] ^ 1]))
        self.assertEqual(problems(party, question(lists=[changed, lists["root"]])), {Problem.BAD_LIST})

    def test_lists_that_cannot_be_used(self) -> None:
        """An issuer that may not sign lists, and a list with a critical extension that nobody knows, for openssl too."""
        issue(
            *("quiet", "/O=Anthill/CN=Anthill Kitchen", "kitchen", "root", "root", LONG),
            AUTHORITY + "keyUsage=critical,keyCertSign\n",
        )
        index, settings = folder() / "strange.index", folder() / "strange.cnf"
        index.write_text("")
        settings.write_text(
            f"[ca]\ndefault_ca=list\n[list]\ndatabase={index}\ndefault_md=sha256\ncrl_extensions=extensions\n"
            "[extensions]\n2.999.1=critical,ASN1:NULL\n"
        )
        openssl(
            *("ca", "-config", settings, "-gencrl", "-out", folder() / "strange.crl"),
            *("-cert", folder() / "kitchen.crt", "-keyfile", folder() / "kitchen.key"),
            *("-crl_lastupdate", "20260101000000Z", "-crl_nextupdate", "20360101000000Z"),
        )
        for case, number in (
            (cases.Case("quiet", "", others=("quiet",), lists=("kitchen", "root")), 35),
            (cases.Case("strange", "", lists=("strange", "root")), 36),
        ):
            with self.subTest(case.name):
                verdict = cases.ask_chain(case, folder())
                self.assertEqual({finding.problem for finding in verdict.problems}, {Problem.BAD_LIST})
                accepts, found = cases.ask_openssl(cases.command(case, folder()))
                self.assertFalse(accepts)
                self.assertIn(number, found)


class RandomChains(unittest.TestCase):
    """Chains made from a seed, with the same four keys and any mixture of mistakes."""

    KEYS = ("root", "kitchen", "party", "other")

    def extensions(self, chance: random.Random, level: int, authority: bool) -> str:
        lines = ["subjectKeyIdentifier=hash", "authorityKeyIdentifier=keyid"]
        constrained = level == 0 or chance.random() < 0.95  # the case "unsaid-root" is about the other ones
        if constrained:
            limit = chance.choice(("", "", ",pathlen:0", ",pathlen:1", ",pathlen:2"))
            is_one = authority if chance.random() < 0.95 else not authority
            lines.append(f"basicConstraints=critical,CA:{'true' + limit if is_one else 'false'}")
        if chance.random() < 0.6:
            uses = ["keyCertSign", "cRLSign"] if authority and chance.random() < 0.9 else ["digitalSignature"]
            lines.append(f"keyUsage=critical,{','.join(uses)}")
        if chance.random() < 0.15:
            lines.append(f"extendedKeyUsage={chance.choice(('serverAuth', 'clientAuth', 'serverAuth,clientAuth'))}")
        if chance.random() < 0.1:
            lines.append(f"2.999.5={chance.choice(('', 'critical,'))}ASN1:NULL")
        return "\n".join(lines) + "\n"

    def test_random_chains(self) -> None:
        """chain and openssl accept the same ones. openssl may stop at the first problem, and chain finds that one too."""
        counts = {True: 0, False: 0}
        for seed in range(150):
            chance = random.Random(seed)
            length = chance.randint(2, 5)
            for level in range(length):
                dates = chance.choices((LONG, PAST, FUTURE), (18, 1, 1))[0]
                issuer, issuer_key = ("", "") if level == 0 else (f"level{level - 1}", self.KEYS[(level - 1) % 4])
                subject = f"/CN=Level {level}"
                if level > 1 and level < length - 1 and chance.random() < 0.2:
                    subject = f"/CN=Level {level - 1}"  # with the key of another level: it is not a root
                if level and chance.random() < 0.05:
                    issuer, issuer_key = "stranger", "other"
                extensions = self.extensions(chance, level, level < length - 1)
                issue(f"level{level}", subject, self.KEYS[level % 4], issuer, issuer_key, dates, extensions)
            others = [f"level{level}" for level in range(1, length - 1)]
            chance.shuffle(others)
            case = cases.Case(
                str(seed),
                "",
                f"level{length - 1}",
                tuple(others),
                "level0",
                purpose=chance.choice((None, None, "serverAuth", "clientAuth")),
            )
            with self.subTest(seed=seed):
                verdict = cases.ask_chain(case, folder())
                accepts, found = cases.ask_openssl(cases.command(case, folder()))
                self.assertEqual(accepts, verdict.accepted, f"{verdict.problems} and {found}")
                known = {
                    number for finding in verdict.problems if finding.problem for number in finding.problem.numbers
                }
                if case.purpose and known & {32, 79}:
                    known.add(26)  # openssl also says that who is not an authority does not serve the purpose
                self.assertLessEqual(set(found), known, f"{verdict.problems} and {found}")
                counts[accepts] += 1
        self.assertGreater(min(counts.values()), 30, counts)


if __name__ == "__main__":
    unittest.main()
