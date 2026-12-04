import java.util.List;

/** What a circuit shows its outputs on, next to its gates: LEDs, a display or nothing. */
enum Panel {
    NONE {
        @Override
        void draw(Drawing drawing, Design design, int orX, int x, int[] outputY) {}
    },

    /** Six LEDs in the places of the dots: 1, 2 and 3 on the left, 4, 5 and 6 on the right. */
    CELL {
        @Override
        void draw(Drawing drawing, Design design, int orX, int x, int[] outputY) {
            tunnels(drawing, design, orX, outputY);
            for (int dot = 0; dot < 6; dot++) {
                boolean left = dot < 3;
                int port = left ? x : x + 60;
                int y = 200 + dot % 3 * 40;
                int tunnel = left ? x - 20 : x + 80;
                String name = design.circuit().outputNames().get(dot);
                drawing.component(
                        2, "LED", port, y, "color", "#e8a33d", "facing", left ? "west" : "east");
                drawing.wire("panel " + name, port, y, tunnel, y);
                tunnel(drawing, name, tunnel, y, left ? "east" : "west");
            }
        }
    },

    /**
     * A display of seven segments, with the pins of segments g, f, a, b at the top and e, d, c
     * below.
     */
    DISPLAY {
        @Override
        void draw(Drawing drawing, Design design, int orX, int x, int[] outputY) {
            tunnels(drawing, design, orX, outputY);
            int y = 260;
            drawing.component(2, "7-Segment Display", x, y, "decimalPoint", "false");
            reach(drawing, "g", x, y, -10, x - 30);
            reach(drawing, "f", x + 10, y, -40, x - 30);
            reach(drawing, "a", x + 20, y, -40, x + 60);
            reach(drawing, "b", x + 30, y, -10, x + 60);
            reach(drawing, "e", x, y + 60, 10, x - 30);
            reach(drawing, "d", x + 10, y + 60, 40, x - 30);
            reach(drawing, "c", x + 20, y + 60, 10, x + 60);
        }

        /** The wire from a pin of the display, up or down and then to the tunnel of its segment. */
        private void reach(Drawing drawing, String segment, int x, int y, int dy, int tunnelX) {
            drawing.wire("panel " + segment, x, y, x, y + dy);
            drawing.wire("panel " + segment, x, y + dy, tunnelX, y + dy);
            tunnel(drawing, segment, tunnelX, y + dy, tunnelX < x ? "east" : "west");
        }
    };

    static Panel of(String circuit) {
        return switch (circuit) {
            case "braille" -> CELL;
            case "seven-segment" -> DISPLAY;
            default -> NONE;
        };
    }

    /** Draws the panel with its left edge at x. */
    abstract void draw(Drawing drawing, Design design, int orX, int x, int[] outputY);

    /** A tunnel under the wire of each output; tunnels with the same label are one wire. */
    private static void tunnels(Drawing drawing, Design design, int orX, int[] outputY) {
        List<String> names = design.circuit().outputNames();
        for (int i = 0; i < names.size(); i++) {
            drawing.wire(names.get(i), orX + 20, outputY[i], orX + 20, outputY[i] + 30);
            tunnel(drawing, names.get(i), orX + 20, outputY[i] + 30, "west");
        }
    }

    private static void tunnel(Drawing drawing, String label, int x, int y, String facing) {
        drawing.component(0, "Tunnel", x, y, "facing", facing, "label", label);
    }
}
