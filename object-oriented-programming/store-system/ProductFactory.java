import java.util.ArrayList;
import java.util.List;

/**
 * One factory per kind of product, in the order the menu numbers them. Each one asks a {@link
 * ProductData} for the values of its kind and builds the product; nobody else has to know which
 * values a kind has.
 *
 * <p>The values are asked for in the order in which they are written in the call of the
 * constructor, since Java evaluates the arguments from left to right. That is also the order of the
 * questions of the menu, and the values of the kind alone come in the order of {@link
 * Product#ownValues}.
 */
enum ProductFactory {
    DRINK("Drink", 2) {
        @Override
        Product create(String name, ProductData data) {
            return new Drink(
                    name,
                    data.text("Alcohol content"),
                    data.measure("Quantity (In ml)", "volume"),
                    data.stock(),
                    data.price());
        }
    },

    RETURNABLE_DRINK("Returnable drink", 3) {
        @Override
        Product create(String name, ProductData data) {
            return new ReturnableDrink(
                    name,
                    data.text("Alcohol content"),
                    data.measure("Quantity (In ml)", "volume"),
                    data.stock(),
                    data.price(),
                    data.money("Bottle deposit"));
        }
    },

    SNACK("Snack", 1) {
        @Override
        Product create(String name, ProductData data) {
            return new Snack(name, data.text("Filling"), data.stock(), data.price());
        }
    };

    private final String kind;
    private final int ownValues;

    ProductFactory(String kind, int ownValues) {
        this.kind = kind;
        this.ownValues = ownValues;
    }

    /**
     * Builds a product of this kind.
     *
     * @throws InvalidValueException if the product refuses a value
     */
    abstract Product create(String name, ProductData data);

    /** The kind of the products it builds, as {@link Product#kind} says it. */
    String kind() {
        return kind;
    }

    /** How many values this kind has besides the name, the stock and the price. */
    int ownValues() {
        return ownValues;
    }

    /**
     * The factory of the kind with the name given.
     *
     * @throws InvalidValueException if there is no such kind
     */
    static ProductFactory ofKind(String kind) {
        List<String> kinds = new ArrayList<>();
        for (ProductFactory factory : values()) {
            if (factory.kind.equals(kind)) {
                return factory;
            }
            kinds.add(factory.kind);
        }
        String last = kinds.remove(kinds.size() - 1);
        throw new InvalidValueException(
                "\""
                        + kind
                        + "\" is not a kind of product. The kinds are "
                        + String.join(", ", kinds)
                        + " and "
                        + last
                        + ".");
    }
}
