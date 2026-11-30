/**
 * Something with a price: what one unit costs, and what a number of units cost together.
 *
 * <p>The default methods give the plain rule, the unit price times the quantity. A class with a
 * deal of its own overrides them.
 */
interface Priced {

    /** What one unit costs. */
    double unitPrice();

    /** What {@code quantity} units cost together. */
    default double priceFor(int quantity) {
        return unitPrice() * quantity;
    }

    /** The rule {@link #priceFor} follows, in a few words. */
    default String pricingRule() {
        return "unit price";
    }
}
