/**
 * The prices of a day without change in the drawer: a total of 1 or more loses its cents, and a
 * smaller one stays as it is, so that nothing is given away.
 */
final class NoCoins implements PricingPolicy {

    @Override
    public String title() {
        return "No coins, cents dropped";
    }

    @Override
    public Money priceFor(Priced item, int quantity) {
        Money total = item.priceFor(quantity);
        Money whole = total.withoutCents();
        return whole.equals(Money.ZERO) ? total : whole;
    }

    @Override
    public String ruleFor(Priced item, int quantity) {
        boolean dropped = !priceFor(item, quantity).equals(item.priceFor(quantity));
        return item.pricingRule() + (dropped ? ", cents dropped" : "");
    }
}
