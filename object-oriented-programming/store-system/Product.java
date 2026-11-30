/**
 * Something the store sells: a name, a unit price and a quantity in stock.
 *
 * <p>Each kind of product extends this class, says what its data card shows between the name and
 * the price, and may change how a quantity is priced.
 */
abstract class Product implements Priced, Printable {
    private final String name;
    private final double price;
    private int stock;

    /**
     * @throws InvalidNameException if the name is blank
     * @throws InvalidPriceException if the price is negative or not a number
     * @throws InvalidQuantityException if the stock is negative
     */
    protected Product(String name, double price, int stock) {
        this.name = Require.name("name of a product", name);
        this.price = Require.price("price", price);
        this.stock = Require.atLeast("stock", 0, stock);
    }

    @Override
    public String name() {
        return name;
    }

    @Override
    public double unitPrice() {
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
     * Takes {@code amount} units out of the stock and returns what they cost together. When it
     * throws, the stock stays as it was.
     *
     * @throws InvalidQuantityException if the amount is below 1
     * @throws InsufficientStockException if the stock holds fewer units than the amount
     */
    public double sell(int amount) throws InsufficientStockException {
        Require.atLeast("quantity to sell", 1, amount);
        if (!checkStock(amount)) {
            throw new InsufficientStockException(name, stock, amount);
        }
        double total = priceFor(amount);
        stock -= amount;
        return total;
    }

    /**
     * Puts {@code amount} units back in the stock.
     *
     * @throws InvalidQuantityException if the amount is below 1, or would take the stock past the
     *     largest {@code int}
     */
    public void restock(int amount) {
        Require.atLeast("quantity to restock", 1, amount);
        if (amount > Integer.MAX_VALUE - stock) {
            throw new InvalidQuantityException(
                    "quantity to restock", "at most " + (Integer.MAX_VALUE - stock), amount);
        }
        stock += amount;
    }

    /** The kind of product, as the menus name it. */
    public abstract String kind();

    /** The lines of the data card that belong to this kind of product, each ending in a newline. */
    protected abstract String details();

    @Override
    public final String toString() {
        return "\n|   Kind: "
                + kind()
                + "|\n|   Name: "
                + name
                + "|\n"
                + details()
                + "|   Price: "
                + price
                + "|\n|   Quantity in stock: "
                + stock
                + "|\n";
    }
}
