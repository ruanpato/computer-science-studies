/** The prices of an ordinary day: each kind of product follows its own rule. */
final class RegularPrices implements PricingPolicy {

    @Override
    public String title() {
        return "Regular prices";
    }

    @Override
    public Money priceFor(Priced item, int quantity) {
        return item.priceFor(quantity);
    }

    @Override
    public String ruleFor(Priced item, int quantity) {
        return item.pricingRule();
    }
}
