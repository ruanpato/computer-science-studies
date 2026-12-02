"""What Huffman coding does to one file: the code table, the sizes, the tree, and gzip beside them."""

import gzip
from dataclasses import dataclass

from coding.container import compress, read_header
from coding.huffman import (
    Leaf,
    Node,
    build_tree,
    canonical_codes,
    code_lengths,
    count_symbols,
    encoded_bits,
    entropy,
    tree_codes,
)
from coding.terminal import Style, percent, symbol_name


@dataclass(frozen=True, slots=True)
class Report:
    counts: dict[int, int]
    from_tree: dict[int, str]
    canonical: dict[int, str]
    original: int  # every size is in bytes, except payload_bits
    header: int
    compressed: int
    payload_bits: int
    gzip: int
    entropy: float

    @property
    def average(self) -> float:
        """Bits per symbol of the code, without the header."""
        return self.payload_bits / self.original if self.original else 0.0


def analyse(data: bytes) -> Report:
    counts = dict(count_symbols(data))
    from_tree = tree_codes(build_tree(counts))
    canonical = canonical_codes(code_lengths(from_tree))
    blob = compress(data)
    return Report(
        counts=counts,
        from_tree=from_tree,
        canonical=canonical,
        original=len(data),
        header=read_header(blob).length,
        compressed=len(blob),
        payload_bits=encoded_bits(counts, canonical),
        gzip=len(gzip.compress(data, 9, mtime=0)),
        entropy=entropy(counts),
    )


def code_table(report: Report, style: Style, top: int | None = None) -> list[str]:
    """One line per symbol, from the shortest code to the longest; with top, only the first ones."""
    if not report.counts:
        return ["The file is empty: there is no symbol and no code."]
    width = max(9, *(len(code) for code in report.canonical.values()))
    ordered = sorted(report.canonical, key=lambda s: (len(report.canonical[s]), s))
    shown = ordered[:top] if top else ordered
    lines = [
        style.bold(
            f"{'symbol':<8}{'count':>8}{'share':>8}{'bits':>6}  {'canonical':<{width}}  from the tree"
        )
    ]
    for symbol in shown:
        count, code = report.counts[symbol], report.canonical[symbol]
        lines.append(
            f"{symbol_name(symbol):<8}{count:>8,}{percent(count, report.original):>8}{len(code):>6}"
            f"  {style.green(f'{code:<{width}}')}  {report.from_tree[symbol]}"
        )
    if len(shown) < len(ordered):
        lines.append(
            style.dim(f"... and {len(ordered) - len(shown)} more symbols (--top 0)")
        )
    return lines


def size_table(report: Report, style: Style) -> list[str]:
    """The sizes, as a share of the original: below 100% the file shrank."""
    rows = [
        ("original", report.original),
        ("Huffman (.huf)", report.compressed),
        ("  header", report.header),
        ("  payload", report.compressed - report.header),
        ("gzip -9", report.gzip),
    ]
    lines = [style.bold(f"{'':<16}{'bytes':>10}{'of original':>13}")]
    lines += [
        f"{name:<16}{size:>10,}{percent(size, report.original):>13}"
        for name, size in rows
    ]
    if report.counts:
        ratio = report.original / report.compressed
        lines += [
            "",
            f"compression ratio   {ratio:.3f} (original / compressed)",
            f"average code        {report.average:.3f} bits per symbol, without the header",
            f"entropy             {report.entropy:.3f} bits per symbol, the least a code by symbol can do",
        ]
    return lines


def tree_view(tree: Node | None, style: Style) -> list[str]:
    """The tree drawn from the root, with the weight of each node and the bit of each edge."""
    if tree is None:
        return ["(empty tree)"]

    lines: list[str] = []
    pending: list[tuple[Node, str, str]] = [(tree, "", "")]
    while pending:
        node, edge, indent = pending.pop()
        if isinstance(node, Leaf):
            lines.append(
                f"{edge}{style.green(symbol_name(node.symbol))} {node.weight:,}"
            )
            continue
        lines.append(f"{edge}({node.weight:,})")
        pending.append((node.one, f"{indent}└─1─ ", f"{indent}     "))
        pending.append((node.zero, f"{indent}├─0─ ", f"{indent}│    "))
    return lines
