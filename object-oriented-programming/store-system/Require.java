/** The rules that the values given to the classes of the store must follow. */
final class Require {
    private Require() {}

    /** A name that is not blank. */
    static String name(String what, String value) {
        if (value == null || value.trim().isEmpty()) {
            throw new InvalidNameException(what);
        }
        return value;
    }

    /** An amount of money of 0 or more. */
    static double price(String what, double value) {
        if (Double.isNaN(value) || Double.isInfinite(value) || value < 0) {
            throw new InvalidPriceException(what, value);
        }
        return value;
    }

    /** A whole number of at least {@code minimum}. */
    static int atLeast(String what, int minimum, int value) {
        if (value < minimum) {
            throw new InvalidQuantityException(what, minimum + " or more", value);
        }
        return value;
    }

    /** A measure greater than 0. */
    static double positive(String what, double value) {
        if (Double.isNaN(value) || Double.isInfinite(value) || value <= 0) {
            throw new InvalidQuantityException(what, "a number greater than 0", value);
        }
        return value;
    }
}
