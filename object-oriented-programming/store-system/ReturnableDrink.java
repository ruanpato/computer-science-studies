/** A drink in a returnable bottle: each bottle carries a deposit, charged with the drink. */
class ReturnableDrink extends Drink {
    private final double deposit;

    public ReturnableDrink(
            String name,
            String alcoholContent,
            double volume,
            int stock,
            double price,
            double deposit) {
        super(name, alcoholContent, volume, stock, price);
        this.deposit = Require.price("deposit", deposit);
    }

    public double deposit() {
        return deposit;
    }

    @Override
    public double priceFor(int quantity) {
        return super.priceFor(quantity) + deposit * quantity;
    }

    @Override
    public String pricingRule() {
        return "plus " + Priced.money(deposit) + " deposit a bottle";
    }

    @Override
    public String kind() {
        return "Returnable drink";
    }

    @Override
    public String summary() {
        return super.summary() + ", deposit " + Priced.money(deposit);
    }

    @Override
    protected String details() {
        return super.details() + "|   Bottle deposit: " + deposit + "|\n";
    }
}
