import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.SortedSet;
import java.util.TreeSet;

/**
 * The file of a circuit for Logisim Evolution. The inputs come in at the top; each one goes down a
 * vertical wire, and its inverse, when a product needs it, down another. A column of AND gates
 * takes its inputs from those wires, and a column of OR gates takes the products. Wires that cross
 * are not connected; a wire that ends on another is.
 *
 * <p>Everything is on the grid of the simulator, of 10 units. No two nets have wires on the same
 * line, which is why an AND gate moves down until its output is on no line that an OR gate reads.
 */
final class Drawing {
    private static final int GRID = 10;

    /** Length of a gate of the size this drawing uses, from its inputs to its output. */
    private static final int GATE = 30;

    private static final int PIN_Y = 100;
    private static final int FIRST_GATE_Y = 190;
    private static final int RAIL_X = 80;
    private static final int RAIL_STEP = 50;
    private static final int INVERSE = 20;

    private final Design design;
    private final StringBuilder components = new StringBuilder();
    private final StringBuilder wires = new StringBuilder();

    /** Where each net has wires: the fixed coordinate, and the ends, of every segment. */
    private final Map<String, List<int[]>> segments = new LinkedHashMap<>();

    private Drawing(Design design) {
        this.design = design;
    }

    static String of(Design design) {
        return new Drawing(design).file();
    }

    private String file() {
        Circuit circuit = design.circuit();
        int inputs = circuit.inputs().size();
        List<Implicant> products = design.products();
        int andX = RAIL_X + inputs * RAIL_STEP + GATE + 20;
        int trackX = andX + 20;
        int orX = trackX + products.size() * GRID + GATE + 20;
        int pinX = orX + 60;

        int[] orY = orRows(products);
        SortedSet<Integer> taken = new TreeSet<>();
        for (int i = 0; i < orY.length; i++) {
            for (int offset : offsets(design.sums().get(i).size())) {
                taken.add(orY[i] + offset);
            }
        }

        text(RAIL_X - 20, 30, circuit.name(), 18);
        Map<Implicant, Integer> productY = new LinkedHashMap<>();
        int bottom = FIRST_GATE_Y - 20;
        for (Implicant product : products) {
            int[] offsets = offsets(product.literals());
            int y = bottom + 20 - offsets[0];
            while (taken.contains(y)) {
                y += GRID;
            }
            productY.put(product, y);
            bottom = y + offsets[offsets.length - 1];
        }

        for (Implicant product : products) {
            int y = productY.get(product);
            int[] offsets = offsets(product.literals());
            int next = 0;
            for (int i = 0; i < inputs; i++) {
                int bit = 1 << (inputs - 1 - i);
                if ((product.mask() & bit) != 0) {
                    boolean inverse = (product.value() & bit) == 0;
                    int railX = RAIL_X + i * RAIL_STEP + (inverse ? INVERSE : 0);
                    int end = product.literals() > 1 ? andX - GATE : andX;
                    wire(rail(i, inverse), railX, y + offsets[next], end, y + offsets[next]);
                    next++;
                }
            }
            if (product.literals() > 1) {
                gate("AND Gate", andX, y, product.literals());
            }
        }

        for (int i = 0; i < inputs; i++) {
            inputPin(circuit.inputs().get(i), i);
        }

        for (int p = 0; p < products.size(); p++) {
            Implicant product = products.get(p);
            String net = net(product);
            int x = trackX + p * GRID;
            wire(net, andX, productY.get(product), x, productY.get(product));
            for (int i = 0; i < orY.length; i++) {
                List<Implicant> sum = order(design.sums().get(i), products);
                int input = sum.indexOf(product);
                if (input >= 0) {
                    int y = orY[i] + offsets(sum.size())[input];
                    wire(net, x, productY.get(product), x, y);
                    wire(net, x, y, sum.size() > 1 ? orX - GATE : orX, y);
                }
            }
        }

        for (int i = 0; i < orY.length; i++) {
            Function output = circuit.outputs().get(i);
            int size = design.sums().get(i).size();
            String net = size > 1 ? output.name() : net(design.sums().get(i).get(0));
            if (size > 1) {
                gate("OR Gate", orX, orY[i], size);
            }
            wire(net, orX, orY[i], pinX, orY[i]);
            component(
                    0,
                    "Pin",
                    pinX,
                    orY[i],
                    "appearance",
                    "NewPins",
                    "facing",
                    "west",
                    "label",
                    output.name(),
                    "labelloc",
                    "east",
                    "type",
                    "output");
        }
        Panel.of(circuit.name()).draw(this, design, orX, pinX + 220, orY);
        segments.forEach(this::write);
        return """
        <?xml version="1.0" encoding="UTF-8" standalone="no"?>
        <project source="5.1.0" version="1.0">
          <lib desc="#Wiring" name="0"/>
          <lib desc="#Gates" name="1"/>
          <lib desc="#I/O" name="2"/>
          <lib desc="#Base" name="3"/>
          <main name="%1$s"/>
          <circuit name="%1$s">
        %2$s%3$s  </circuit>
        </project>
        """
                .formatted(circuit.simulatorName(), components, wires);
    }

    /**
     * The line of each OR gate: spread over the height of the AND gates, at least 60 units apart.
     */
    private int[] orRows(List<Implicant> products) {
        int height = products.stream().mapToInt(product -> 20 + span(product.literals())).sum();
        int needed = design.sums().stream().mapToInt(sum -> 50 + span(sum.size())).sum();
        int spare = Math.max(0, height - needed) / design.sums().size() / GRID * GRID;
        int[] rows = new int[design.sums().size()];
        int top = FIRST_GATE_Y + spare / 2 / GRID * GRID;
        for (int i = 0; i < rows.length; i++) {
            int[] offsets = offsets(design.sums().get(i).size());
            rows[i] = top - offsets[0];
            top = rows[i] + offsets[offsets.length - 1] + 50 + spare;
        }
        return rows;
    }

    private static int span(int inputs) {
        int[] offsets = offsets(inputs);
        return offsets[inputs - 1] - offsets[0];
    }

    /**
     * The lines of the inputs of a gate, from the line of its output: 10 units apart, skipping it
     * if even.
     */
    static int[] offsets(int inputs) {
        int[] offsets = new int[inputs];
        for (int i = 0; i < inputs; i++) {
            int place = i - inputs / 2;
            offsets[i] = GRID * (inputs % 2 == 0 && place >= 0 ? place + 1 : place);
        }
        return offsets;
    }

    /** The products of a sum in the order of the circuit, which is the order of their lines. */
    private static List<Implicant> order(List<Implicant> sum, List<Implicant> products) {
        return products.stream().filter(sum::contains).toList();
    }

    private static String rail(int input, boolean inverse) {
        return "input " + input + (inverse ? " inverted" : "");
    }

    /** The net of a product; a product of one literal is the wire of that literal. */
    private String net(Implicant product) {
        if (product.literals() > 1) {
            return "product " + product.mask() + " " + product.value();
        }
        int inputs = design.circuit().inputs().size();
        int input = inputs - 1 - Integer.numberOfTrailingZeros(product.mask());
        return rail(input, product.value() == 0);
    }

    /**
     * The pin of an input at the top, its NOT gate when it has one, and the wires down to the AND
     * gates.
     */
    private void inputPin(String name, int input) {
        int x = RAIL_X + input * RAIL_STEP;
        component(
                0,
                "Pin",
                x,
                PIN_Y,
                "appearance",
                "NewPins",
                "facing",
                "south",
                "label",
                name,
                "labelloc",
                "north");
        wire(rail(input, false), x, PIN_Y, x, lowest(rail(input, false), PIN_Y));
        if (design.inverted().contains(input)) {
            wire(rail(input, false), x, PIN_Y, x, PIN_Y + 20);
            wire(rail(input, false), x, PIN_Y + 20, x + INVERSE, PIN_Y + 20);
            component(1, "NOT Gate", x + INVERSE, PIN_Y + 40, "facing", "south", "size", "20");
            String rail = rail(input, true);
            wire(rail, x + INVERSE, PIN_Y + 40, x + INVERSE, lowest(rail, PIN_Y + 40));
        }
    }

    private int lowest(String net, int otherwise) {
        return segments.getOrDefault(net, List.of()).stream()
                .mapToInt(segment -> segment[1])
                .max()
                .orElse(otherwise);
    }

    private void gate(String kind, int x, int y, int inputs) {
        component(1, kind, x, y, "inputs", "" + inputs, "size", "" + GATE);
    }

    void text(int x, int y, String words, int size) {
        component(
                3, "Text", x, y, "font", "SansSerif bold " + size, "halign", "left", "text", words);
    }

    void component(int library, String kind, int x, int y, String... attributes) {
        components.append(
                "    <comp lib=\"%d\" loc=\"(%d,%d)\" name=\"%s\"".formatted(library, x, y, kind));
        if (attributes.length == 0) {
            components.append("/>\n");
            return;
        }
        components.append(">\n");
        for (int i = 0; i < attributes.length; i += 2) {
            components.append(
                    "      <a name=\"%s\" val=\"%s\"/>\n"
                            .formatted(attributes[i], attributes[i + 1]));
        }
        components.append("    </comp>\n");
    }

    /** Adds a straight wire to a net. */
    void wire(String net, int x1, int y1, int x2, int y2) {
        if (x1 != x2 || y1 != y2) {
            segments.computeIfAbsent(net, name -> new ArrayList<>())
                    .add(
                            new int[] {
                                Math.min(x1, x2),
                                Math.min(y1, y2),
                                Math.max(x1, x2),
                                Math.max(y1, y2)
                            });
        }
    }

    /** Writes the wires of a net, cut at every point where another wire of the net ends on them. */
    private void write(String net, List<int[]> segments) {
        SortedSet<String> pieces = new TreeSet<>();
        for (int[] s : segments) {
            SortedSet<Integer> cuts = new TreeSet<>();
            boolean vertical = s[0] == s[2];
            for (int[] other : segments) {
                for (int end = 0; end < 4; end += 2) {
                    int x = other[end];
                    int y = other[end + 1];
                    if (x >= s[0] && x <= s[2] && y >= s[1] && y <= s[3]) {
                        cuts.add(vertical ? y : x);
                    }
                }
            }
            Integer from = null;
            for (int cut : cuts) {
                if (from != null) {
                    pieces.add(
                            vertical ? piece(s[0], from, s[0], cut) : piece(from, s[1], cut, s[1]));
                }
                from = cut;
            }
        }
        pieces.forEach(wires::append);
    }

    private static String piece(int x1, int y1, int x2, int y2) {
        return "    <wire from=\"(%d,%d)\" to=\"(%d,%d)\"/>\n".formatted(x1, y1, x2, y2);
    }
}
