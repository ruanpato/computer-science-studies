import java.util.List;

/**
 * Something the store sells: a name, a unit price and a quantity in stock.
 *
 * <p>Each kind of product extends this class, says what its data card shows between the name and
 * the price, and may change how a quantity is priced.
 */
abstract class Product implements Priced, Printable {
    private final String name;
    private final Money price;
    private int stock;
    private StockObservers observers = new StockObservers();

    /**
     * @throws InvalidNameException if the name is blank
     * @throws InvalidPriceException if the price is negative
     * @throws InvalidQuantityException if the stock is negative
     */
    protected Product(String name, Money price, int stock) {
        this.name = Require.name("name of a product", name);
        this.price = Require.price("price", price);
        this.stock = Require.atLeast("stock", 0, stock);
    }

    @Override
    public String name() {
        return name;
    }

    @Override
    public Money unitPrice() {
        return price;
    }

    public int stock() {
        return stock;
    }

    /** Whether the stock holds {@code amount} units. */
    public boolean checkStock(int amount) {
        return amount <= stock;
    }

    /**
     * Throws what {@link #sell} would throw for {@code amount} units, without selling them.
     *
     * @throws InvalidQuantityException if the amount is below 1
     * @throws InsufficientStockException if the stock holds fewer units than the amount
     * @throws IllegalStateException if an observer of the stock asks for it
     */
    public void checkSale(int amount) throws InsufficientStockException {
        observers.checkNotTelling();
        Require.atLeast("quantity to sell", 1, amount);
        if (!checkStock(amount)) {
            throw new InsufficientStockException(name, stock, amount);
        }
    }

    /**
     * Sells {@code amount} units by the rule of the kind, like {@link #sell(int, PricingPolicy)}.
     */
    public Money sell(int amount) throws InsufficientStockException {
        return sell(amount, new RegularPrices());
    }

    /**
     * Takes {@code amount} units out of the stock, tells who watches it and returns what the units
     * cost together with the prices given. When it throws, the stock stays as it was.
     *
     * @throws InvalidQuantityException if the amount is below 1
     * @throws InsufficientStockException if the stock holds fewer units than the amount
     * @throws InvalidPriceException if the prices give a negative total
     */
    public Money sell(int amount, PricingPolicy prices) throws InsufficientStockException {
        checkSale(amount);
        Money total = Require.notNegative("total of a sale", prices.priceFor(this, amount));
        changeStock(-amount);
        return total;
    }

    /** The only place where the stock changes. */
    private void changeStock(int units) {
        int before = stock;
        stock += units;
        observers.tell(new StockChange(name, before, stock));
    }

    /** From now on, the changes of the stock are told to the observers given, and to no other. */
    void tellChangesTo(StockObservers observers) {
        this.observers = observers;
    }

    /**
     * Puts {@code amount} units back in the stock and tells who watches it.
     *
     * @throws InvalidQuantityException if the amount is below 1, or would take the stock past the
     *     largest {@code int}
     * @throws IllegalStateException if an observer of the stock asks for it
     */
    public void restock(int amount) {
        observers.checkNotTelling();
        Require.atLeast("quantity to restock", 1, amount);
        if (amount > Integer.MAX_VALUE - stock) {
            throw new InvalidQuantityException(
                    "quantity to restock", "at most " + (Integer.MAX_VALUE - stock), amount);
        }
        changeStock(amount);
    }

    /** The kind of product, as the menus name it. */
    public abstract String kind();

    /** The lines of the data card that belong to this kind of product, each ending in a newline. */
    protected abstract String details();

    /**
     * The values that only this kind of product has, as texts and in the order of its constructor.
     * With the kind, the name, the stock and the price, they are all it takes to build it again.
     */
    public abstract List<String> ownValues();

    @Override
    public final String toString() {
        return "\n|   Kind: "
                + kind()
                + "|\n|   Name: "
                + name
                + "|\n"
                + details()
                + "|   Price: "
                + price.decimal()
                + "|\n|   Quantity in stock: "
                + stock
                + "|\n";
    }
}
