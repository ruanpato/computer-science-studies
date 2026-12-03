/**
 * A percentage off what each kind of product charges by its own rule. The deposit of a bottle stays
 * whole, since it goes back to the customer whole. The discount is worked out on the units together
 * and rounded to the cent once.
 */
final class PercentOff implements PricingPolicy {
    private final String name;
    private final int percent;

    /**
     * @throws InvalidNameException if the name is blank
     * @throws InvalidQuantityException if the percentage is not between 1 and 100
     */
    PercentOff(String name, int percent) {
        this.name = Require.name("name of the prices", name);
        this.percent = Require.atLeast("percentage off", 1, percent);
        if (percent > 100) {
            throw new InvalidQuantityException("percentage off", "100 or less", percent);
        }
    }

    @Override
    public String title() {
        return name + ", " + percent + "% off";
    }

    @Override
    public Money priceFor(Priced item, int quantity) {
        Money deposit = item.depositFor(quantity);
        return item.priceFor(quantity).minus(deposit).percent(100 - percent).plus(deposit);
    }

    @Override
    public String ruleFor(Priced item, int quantity) {
        return percent + "% off, " + item.pricingRule();
    }
}
