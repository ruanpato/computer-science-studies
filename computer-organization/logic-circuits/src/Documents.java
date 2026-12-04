import java.util.ArrayList;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * The parts of the READMEs that the program writes: each one goes between a comment that names it
 * and a comment that ends it, so that no table, map or count in them is typed by hand.
 */
final class Documents {
    private static final Pattern PART =
            Pattern.compile("(?s)(<!-- generated: ([^\\n]*?) -->\\n).*?(<!-- end -->)");

    private final Commands commands;

    Documents(Commands commands) {
        this.commands = commands;
    }

    /** The text with every generated part made again. */
    String fill(String text, boolean portuguese) {
        return PART.matcher(text)
                .replaceAll(part -> {
                    String made = make(List.of(part.group(2).split(" ")), portuguese);
                    return Matcher.quoteReplacement(
                            part.group(1) + "\n" + made + "\n" + part.group(3));
                });
    }

    private String make(List<String> part, boolean portuguese) {
        List<String> rest = part.subList(1, part.size());
        return switch (part.get(0)) {
            case "run" -> session(rest);
            case "rows" -> rows(Circuit.named(rest.get(0)), portuguese);
            case "unused" -> unused(Circuit.named(rest.get(0)), portuguese);
            case "sums" -> sums(Circuit.named(rest.get(0)), portuguese);
            case "gates" -> gates(portuguese);
            case "diagram" -> diagram(Design.simplified(Circuit.named(rest.get(0))));
            default -> throw new IllegalArgumentException("no generated part is called " + part);
        };
    }

    private String session(List<String> command) {
        return "```text\n$ ./run computer-organization/logic-circuits run "
                + String.join(" ", command)
                + "\n"
                + commands.run(command)
                + "```\n";
    }

    private static String line(List<String> cells) {
        return "| " + String.join(" | ", cells) + " |\n";
    }

    private static String head(List<String> titles) {
        return line(titles) + "|" + "---|".repeat(titles.size()) + "\n";
    }

    private static boolean isBraille(Circuit circuit) {
        return circuit.name().equals("braille");
    }

    /**
     * The rows whose outputs the table asks for, with the letter and the cell of each row of
     * braille.
     */
    private static String rows(Circuit circuit, boolean portuguese) {
        List<String> titles = new ArrayList<>();
        titles.add(portuguese ? "Linha" : "Row");
        if (isBraille(circuit)) {
            titles.add(portuguese ? "Letra" : "Letter");
        }
        titles.addAll(circuit.inputs());
        titles.addAll(circuit.outputNames());
        if (isBraille(circuit)) {
            titles.add(portuguese ? "Cela" : "Cell");
        }
        StringBuilder text = new StringBuilder(head(titles));
        for (int row = 0; row < circuit.rows(); row++) {
            String outputs = circuit.asked(row);
            if (outputs.indexOf('x') < 0) {
                List<String> cells = new ArrayList<>();
                cells.add("" + row);
                if (isBraille(circuit)) {
                    cells.add(row > 0 ? "" + (char) ('`' + row) : portuguese ? "espaço" : "space");
                }
                cells.addAll(List.of(KarnaughMap.bits(row, circuit.inputs().size()).split("")));
                cells.addAll(List.of(outputs.split("")));
                if (isBraille(circuit)) {
                    cells.add("" + Glyphs.unicode(outputs));
                }
                text.append(line(cells));
            }
        }
        return text.toString();
    }

    /**
     * What the simplified converter gives in the rows that do not matter, and the characters there.
     */
    private static String unused(Circuit circuit, boolean portuguese) {
        Design design = Design.simplified(circuit);
        StringBuilder text =
                new StringBuilder(
                        head(
                                portuguese
                                        ? List.of("Linha", "Caracteres", "Pontos", "Cela")
                                        : List.of("Row", "Characters", "Dots", "Cell")));
        for (int row : circuit.outputs().get(0).dontCares()) {
            String outputs = design.evaluate(row);
            List<String> dots = new ArrayList<>();
            for (int dot = 0; dot < outputs.length(); dot++) {
                if (outputs.charAt(dot) == '1') {
                    dots.add("" + (dot + 1));
                }
            }
            String second =
                    row == 31 ? "DEL" : "`" + (row == 28 ? "\\|" : "" + (char) (96 + row)) + "`";
            String characters = "`%c`, %s".formatted((char) (64 + row), second);
            text.append(
                    line(
                            List.of(
                                    "" + row,
                                    characters,
                                    String.join("-", dots),
                                    "" + Glyphs.unicode(outputs))));
        }
        return text.toString();
    }

    /** The simplified sum of each output, with the size of the one that the table gives. */
    private static String sums(Circuit circuit, boolean portuguese) {
        Design design = Design.simplified(circuit);
        StringBuilder text =
                new StringBuilder(
                        head(
                                portuguese
                                        ? List.of(
                                                "Saída",
                                                "Linhas com 1",
                                                "Produtos",
                                                "Expressão simplificada")
                                        : List.of(
                                                "Output",
                                                "Rows with 1",
                                                "Products",
                                                "Simplified expression")));
        for (Function output : circuit.outputs()) {
            List<Implicant> sum = design.sum(output.name());
            text.append(
                    line(
                            List.of(
                                    "`" + output.name() + "`",
                                    "" + output.ones().size(),
                                    "" + sum.size(),
                                    "$`" + design.latex(sum) + "`$")));
        }
        return text.toString();
    }

    private static String gates(boolean portuguese) {
        StringBuilder text =
                new StringBuilder(
                        head(
                                portuguese
                                        ? List.of(
                                                "Circuito",
                                                "Produtos",
                                                "NOT",
                                                "AND",
                                                "OR",
                                                "Portas",
                                                "Entradas de portas")
                                        : List.of(
                                                "Circuit",
                                                "Products",
                                                "NOT",
                                                "AND",
                                                "OR",
                                                "Gates",
                                                "Gate inputs")));
        for (Circuit circuit : Circuit.ALL) {
            for (GateRow row : GateRow.of(circuit)) {
                Design.Gates gates = row.gates();
                text.append(
                        line(
                                List.of(
                                        "`" + circuit.name() + "`",
                                        portuguese ? row.portugueseName() : row.name(),
                                        "" + gates.nots(),
                                        "" + gates.ands(),
                                        "" + gates.ors(),
                                        "" + gates.total(),
                                        "" + gates.gateInputs())));
            }
        }
        return text.toString();
    }

    /**
     * The gates in Mermaid. Each AND gate carries its product; a product of one literal is a wire.
     * The inputs are drawn only in a circuit without NOT gates: elsewhere the product of a gate
     * names them.
     */
    private static String diagram(Design design) {
        StringBuilder text = new StringBuilder("```mermaid\nflowchart LR\n");
        boolean drawInputs = design.inverted().isEmpty();
        List<Implicant> products = design.products();
        for (int p = 0; p < products.size(); p++) {
            String product = design.text(products.get(p));
            boolean gate = products.get(p).literals() > 1;
            text.append(
                    (gate ? "    p%d[\"AND: %s\"]\n" : "    p%d([\"%s\"])\n")
                            .formatted(p, product));
            if (drawInputs) {
                for (String input : product.split(" ")) {
                    text.append("    in_%1$s([%1$s]) --> p%2$d\n".formatted(input, p));
                }
            }
        }
        for (int i = 0; i < design.sums().size(); i++) {
            List<String> sources =
                    design.sums().get(i).stream()
                            .map(products::indexOf)
                            .sorted()
                            .map(product -> "p" + product)
                            .toList();
            text.append("    %s --> or_%d{{OR}}\n".formatted(String.join(" & ", sources), i));
            text.append(
                    "    or_%d --> out_%d([%s])\n"
                            .formatted(i, i, design.circuit().outputNames().get(i)));
        }
        return text.append("```\n").toString();
    }
}
