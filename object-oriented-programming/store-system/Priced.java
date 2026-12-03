/**
 * Something with a price: what one unit costs, and what a number of units cost together.
 *
 * <p>The default methods give the plain rule, the unit price times the quantity. A class with a
 * deal of its own overrides them.
 */
interface Priced {

    /** What one unit costs. */
    Money unitPrice();

    /**
     * What {@code quantity} units cost together.
     *
     * @throws InvalidQuantityException if the quantity is negative
     */
    default Money priceFor(int quantity) {
        return unitPrice().times(Require.atLeast("quantity", 0, quantity));
    }

    /** The part of {@link #priceFor} that the customer gets back with the empty bottles. */
    default Money depositFor(int quantity) {
        return Money.ZERO;
    }

    /** The rule {@link #priceFor} follows, in a few words. */
    default String pricingRule() {
        return "unit price";
    }
}
