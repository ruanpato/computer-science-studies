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

    private static final Money PRICE_LIMIT = Money.of("1000000000000");

    /** An amount of money of 0 or more, and below a limit that no price comes near. */
    static Money price(String what, Money value) {
        notNegative(what, value);
        if (value.compareTo(PRICE_LIMIT) >= 0) {
            throw new InvalidPriceException(what, "below " + PRICE_LIMIT, value.decimal());
        }
        return value;
    }

    /** An amount of money of 0 or more, with no limit: a total can be larger than any price. */
    static Money notNegative(String what, Money value) {
        if (value.compareTo(Money.ZERO) < 0) {
            throw new InvalidPriceException(what, "a number of 0 or more", value.decimal());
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
