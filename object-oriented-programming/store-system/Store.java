import java.util.ArrayList;
import java.util.List;

/** Everything the store holds: the company that runs it, its products, customers and employees. */
class Store {
    private final Company company;
    private final Catalog catalog = new Catalog();
    private final List<Customer> customers = new ArrayList<>();
    private final List<Employee> employees = new ArrayList<>();

    public Store(Company company) {
        this.company = company;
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
