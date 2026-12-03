import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * The products of the store, each under a name that no other product has. Who watches the stock
 * hears of the changes of every product, including the ones added later.
 */
class Catalog {
    private final List<Product> products = new ArrayList<>();
    private final StockObservers observers = new StockObservers();

    /** Adds a product, unless another one has its name; then the catalog stays as it was. */
    public void add(Product product) throws DuplicateProductException {
        if (contains(product.name())) {
            throw new DuplicateProductException(product.name());
        }
        products.add(product);
        product.tellChangesTo(observers);
    }

    /** Tells the changes of the stock to {@code observer} too, from the next one on. */
    public void addStockObserver(StockObserver observer) {
        observers.add(observer);
    }

    /** Stops telling the changes of the stock to {@code observer}. */
    public void removeStockObserver(StockObserver observer) {
        observers.remove(observer);
    }

    public boolean contains(String name) {
        for (Product product : products) {
            if (product.name().equals(name)) {
                return true;
            }
        }
        return false;
    }

    /** The product with the name given. */
    public Product find(String name) throws UnknownProductException {
        for (Product product : products) {
            if (product.name().equals(name)) {
                return product;
            }
        }
        throw new UnknownProductException(name);
    }

    /** The products, in the order they were added; the list cannot be changed. */
    public List<Product> products() {
        return Collections.unmodifiableList(products);
    }
}
