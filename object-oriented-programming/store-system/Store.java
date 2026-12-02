import java.time.Clock;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * Everything the store holds: the company that runs it, its products, customers and employees, and
 * the sales it made.
 */
class Store {
    private final Company company;
    private final Catalog catalog = new Catalog();
    private final List<Customer> customers = new ArrayList<>();
    private final List<Employee> employees = new ArrayList<>();
    private final List<Sale> sales = new ArrayList<>();
    private final Clock clock;

    public Store(Company company) {
        this(company, Clock.systemDefaultZone());
    }

    /** A store whose sales are dated by the clock given. */
    public Store(Company company, Clock clock) {
        this.company = company;
        this.clock = clock;
    }

    public Company company() {
        return company;
    }

    public Catalog catalog() {
        return catalog;
    }

    /** The customers, in the order they were registered. */
    public List<Customer> customers() {
        return customers;
    }

    /** The employees, in the order they were hired. */
    public List<Employee> employees() {
        return employees;
    }

    /** The sales, in the order they were made; the list cannot be changed. */
    public List<Sale> sales() {
        return Collections.unmodifiableList(sales);
    }

    /**
     * Sells {@code quantity} units of the product with the name given, dated now, and returns the
     * sale. When it throws, the stock and the sales stay as they were.
     *
     * @throws InvalidQuantityException if the quantity is below 1
     */
    public Sale sell(String name, int quantity)
            throws UnknownProductException, InsufficientStockException {
        Product product = catalog.find(name);
        LocalDateTime now = LocalDateTime.now(clock).truncatedTo(ChronoUnit.SECONDS);
        Money total = product.sell(quantity);
        Sale sale =
                new Sale(
                        now,
                        product.kind(),
                        product.name(),
                        quantity,
                        product.pricingRule(),
                        total);
        sales.add(sale);
        return sale;
    }

    /** Adds a sale made earlier; the stock does not change. */
    public void addPastSale(Sale sale) {
        sales.add(sale);
    }

    /** The products, the customers, the employees and the company, in one list. */
    public List<Printable> everything() {
        List<Printable> everything = new ArrayList<>();
        everything.addAll(catalog.products());
        everything.addAll(customers);
        everything.addAll(employees);
        everything.add(company);
        return everything;
    }
}
