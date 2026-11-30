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

    protected Product(String name, double price, int stock) {
        this.name = name;
        this.price = price;
        this.stock = stock;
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

    /** Takes {@code amount} units out of the stock and returns what they cost together. */
    public double sell(int amount) {
        stock -= amount;
        return priceFor(amount);
    }

    /** Puts {@code amount} units back in the stock. */
    public void restock(int amount) {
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
