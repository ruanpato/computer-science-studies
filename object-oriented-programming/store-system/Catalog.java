import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** The products of the store, each under a name that no other product has. */
class Catalog {
    private final List<Product> products = new ArrayList<>();

    /** Adds a product, unless another one has its name; then the catalog stays as it was. */
    public void add(Product product) throws DuplicateProductException {
        if (contains(product.name())) {
            throw new DuplicateProductException(product.name());
        }
        products.add(product);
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
