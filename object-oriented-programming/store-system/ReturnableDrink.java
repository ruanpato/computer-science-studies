import java.util.ArrayList;
import java.util.List;

/** A drink in a returnable bottle: each bottle carries a deposit, charged with the drink. */
class ReturnableDrink extends Drink {
    private final Money deposit;

    public ReturnableDrink(
            String name,
            String alcoholContent,
            double volume,
            int stock,
            Money price,
            Money deposit) {
        super(name, alcoholContent, volume, stock, price);
        this.deposit = Require.price("deposit", deposit);
    }

    public Money deposit() {
        return deposit;
    }

    @Override
    public Money priceFor(int quantity) {
        return super.priceFor(quantity).plus(depositFor(quantity));
    }

    @Override
    public Money depositFor(int quantity) {
        return deposit.times(quantity);
    }

    @Override
    public String pricingRule() {
        return "plus " + deposit + " deposit a bottle";
    }

    @Override
    public String kind() {
        return "Returnable drink";
    }

    @Override
    public String summary() {
        return super.summary() + ", deposit " + deposit;
    }

    @Override
    public List<String> ownValues() {
        List<String> values = new ArrayList<>(super.ownValues());
        values.add(deposit.decimal());
        return values;
    }

    @Override
    protected String details() {
        return super.details() + "|   Bottle deposit: " + deposit.decimal() + "|\n";
    }
}
