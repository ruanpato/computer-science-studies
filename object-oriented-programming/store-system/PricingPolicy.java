/**
 * The prices of the day: a way to price any number of units of any product, which the store can
 * exchange for another one while it is open.
 *
 * <p>A policy starts from what the product says of itself through {@link Priced}, so a kind of
 * product with a deal of its own keeps it, and the policy needs to know no kind.
 */
interface PricingPolicy {

    /** The name of the policy, for who chooses it. */
    String title();

    /**
     * What {@code quantity} units of the item cost together on a day with these prices.
     *
     * @throws InvalidQuantityException if the quantity is negative
     */
    Money priceFor(Priced item, int quantity);

    /** The rule that {@link #priceFor} follows for these units, in a few words. */
    String ruleFor(Priced item, int quantity);
}
