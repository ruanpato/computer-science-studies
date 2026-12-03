"""A scripted session: seven scenes, each one checked. It stops with exit status 1 at the first check that fails."""

import tempfile
from pathlib import Path
from typing import TextIO

from chain import cases, https, report
from chain.certificate import certificates
from chain.report import Style
from chain.verify import Problem, Question, verify


def play(out: TextIO, style: Style) -> int:
    with tempfile.TemporaryDirectory() as name:
        return Demo(Path(name), out, style).play()


class Demo:
    def __init__(self, folder: Path, out: TextIO, style: Style) -> None:
        self.folder, self.out, self.style, self.scene = folder, out, style, 0

    def title(self, text: str, *more: str) -> None:
        self.scene += 1
        print(
            self.style.bold(f"== Scene {self.scene}. {text}"),
            *(f"   {line}" for line in more),
            "",
            sep="\n",
            file=self.out,
        )

    def show(self, lines: list[str]) -> None:
        print(*(f"   {line}".rstrip() for line in lines), "", sep="\n", file=self.out)

    def check(self, right: bool, text: str) -> None:
        paint = self.style.green if right else self.style.red
        print(paint(f"   {'checked' if right else 'FAILED'}: {text}"), file=self.out)
        print(file=self.out)
        if not right:
            raise AssertionError(text)

    def play(self) -> int:
        try:
            self.scenes()
        except AssertionError:
            return 1
        return 0

    def scenes(self) -> None:
        self.title(
            "Three keys and three certificates",
            "The ants open an authority. The root signs the kitchen, and the kitchen signs the server party.test.",
        )
        cases.make(self.folder)
        root, kitchen, party = (certificates(self.folder / f"{name}.crt")[0] for name in ("root", "kitchen", "party"))
        self.show(
            report.columns(
                [("certificate of", "signed by"), *((str(x.subject), str(x.issuer)) for x in (root, kitchen, party))]
            )
        )
        self.check(root.signs_itself and not party.signs_itself, "only the root signs itself")

        self.title("What is in a certificate", "A name and a key, who says that they go together, and until when.")
        self.show(report.certificate_report(party, self.style))
        self.check(party.issuer == kitchen.subject, "the issuer of the server is the subject of the kitchen")

        self.title(
            "A signature is a power",
            "Anybody can raise it to the public exponent. Only the kitchen could make a number that gives this block.",
        )
        lines, right = report.signature_report(party, kitchen, self.style)
        self.show(lines)
        self.check(right, "the block ends with the digest of the certificate")

        self.title("Up to the root", "A visitor of party.test trusts the root, and has never heard of the kitchen.")
        question = Question([root], cases.DATE, [kitchen], host="party.test", purpose="serverAuth")
        verdict = verify(party, question)
        self.show(report.verdict_report(verdict, self.style))
        self.check(
            verdict.accepted and len(verdict.path) == 3, "three certificates, and everything on the way is right"
        )

        self.title("The server gets ambitious", "It signs a certificate for sweets.party.test with its own key.")
        sweets = certificates(self.folder / "by-server.crt")[0]
        verdict = verify(sweets, Question([root], cases.DATE, [party, kitchen]))
        self.show(report.verdict_report(verdict, self.style))
        found = {finding.problem for finding in verdict.problems}
        self.check(
            Problem.NOT_AN_AUTHORITY in found and Problem.SIGNATURE not in found,
            "every signature is right, and it is refused",
        )

        self.title("All the cases, beside openssl", "The same question to both, on the same date.")
        lines, right = report.cases_report(self.folder, self.style)
        self.show(lines)
        self.check(right, f"the {len(cases.CASES)} cases went as they should")

        self.title("On the network", "A server in this computer, and three clients, with the TLS of Python.")
        with https.serving(self.folder) as port:
            answers = [https.visit(port, self.folder / f"{root}.crt", host) for _, root, host in report.VISITS]
        self.show(report.visits_report(answers, self.style))
        self.check(
            [answer.page is not None for answer in answers] == [True, False, False],
            "the page is only for who asked for this host and trusts this root",
        )
