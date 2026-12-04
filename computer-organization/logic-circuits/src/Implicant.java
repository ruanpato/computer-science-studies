/**
 * A product of literals over the input bits of a table.
 *
 * @param mask the bits that appear in the product
 * @param value the value each of those bits must have; 0 in the bits that do not appear
 */
record Implicant(int mask, int value) implements Comparable<Implicant> {

    /** The product of all the inputs that is 1 only in that row of the table. */
    static Implicant minterm(int row, int inputs) {
        return new Implicant((1 << inputs) - 1, row);
    }

    /** Whether the product is 1 in a row of the table. */
    boolean covers(int row) {
        return (row & mask) == value;
    }

    int literals() {
        return Integer.bitCount(mask);
    }

    /**
     * Products with fewer literals first, and then by the inputs they use, the first input first.
     */
    @Override
    public int compareTo(Implicant other) {
        int byLiterals = Integer.compare(literals(), other.literals());
        if (byLiterals != 0) {
            return byLiterals;
        }
        int byMask = Integer.compare(other.mask, mask);
        return byMask != 0 ? byMask : Integer.compare(other.value, value);
    }
}
