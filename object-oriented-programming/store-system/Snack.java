/** A snack from the counter, sold three for the price of two. */
class Snack extends Product {
    private final String filling;

    public Snack(String name, String filling, int stock, double price) {
        super(name, price, stock);
        this.filling = filling;
    }

    /** Every third snack is free: the customer pays for the others. */
    @Override
    public double priceFor(int quantity) {
        return unitPrice() * (quantity - quantity / 3);
    }

    @Override
    public String pricingRule() {
        return "3 for the price of 2";
    }

    @Override
    public String kind() {
        return "Snack";
    }

    @Override
    public String summary() {
        return "filled with " + filling + ", " + stock() + " in stock";
    }

    @Override
    protected String details() {
        return "|   Filling: " + filling + "|\n";
    }
}
