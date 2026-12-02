import java.util.Collections;
import java.util.List;

/** A snack from the counter, sold three for the price of two. */
class Snack extends Product {
    private final String filling;

    public Snack(String name, String filling, int stock, Money price) {
        super(name, price, stock);
        this.filling = Require.name("filling", filling);
    }

    /** Every third snack is free: the customer pays for the others. */
    @Override
    public Money priceFor(int quantity) {
        Require.atLeast("quantity", 0, quantity);
        return unitPrice().times(quantity - quantity / 3);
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
    public List<String> ownValues() {
        return Collections.singletonList(filling);
    }

    @Override
    protected String details() {
        return "|   Filling: " + filling + "|\n";
    }
}
