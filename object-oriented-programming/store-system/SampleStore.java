import java.util.List;

/** The store a new session starts with: sample products, customers and employees. */
final class SampleStore {
    private SampleStore() {}

    static Store create() {
        Store store =
                new Store(
                        new Company("Bodega do Joãozin", "00.000.000/0001-00", "+55-00 0000-0000"));
        addProducts(store.catalog());
        List<Customer> customers = store.customers();
        customers.add(new Customer("Coltrane", "000.000.000-00", true, "+1-001-709-1967"));
        customers.add(new Customer("Charlie Sheen", "123-456-789-10", false, "+1-911-910-9798"));
        customers.add(
                new Customer(
                        "Palindrumus sumurdnilaP", "0123-456-654-3210", true, "+1221-5555-1221"));
        List<Employee> employees = store.employees();
        employees.add(
                new Employee(
                        "Ada Crosby",
                        "Bodegueiro",
                        "+44-20-7946-0963",
                        "000.000.000-00",
                        Money.of("101218.15"),
                        "14/08/1977"));
        employees.add(
                new Employee(
                        "Albert Armstrong",
                        "Bodegueiro",
                        "+49-00-000-00000",
                        "000.000.000-00",
                        Money.of("140418.79"),
                        "06/06/1971"));
        employees.add(
                new Employee(
                        "Alan Martin",
                        "Bodegueiro",
                        "+44-20-1954-1995",
                        "000.000.000-00",
                        Money.of("230619.12"),
                        "25/12/1995"));
        return store;
    }

    /** The products the store starts with. */
    private static void addProducts(Catalog catalog) {
        try {
            catalog.add(new Drink("Whisky", "48.8", 900, 15, Money.of("300.5")));
            catalog.add(
                    new Drink(
                            "Mixtus Artis Cabernet Sauvignon Merlot 2017",
                            "11,5",
                            750,
                            41,
                            Money.of("21.99")));
            catalog.add(new Drink("Corote", "100", 500, 150, Money.of("1.5")));
            catalog.add(
                    new ReturnableDrink(
                            "Litrão Estupidamente Gelado",
                            "4.7",
                            1000,
                            48,
                            Money.of("8.9"),
                            Money.of("1.5")));
            catalog.add(new Snack("Pastel de Vento", "air", 30, Money.of("2.0")));
            catalog.add(new Snack("Coxinha de Ontem", "yesterday's chicken", 12, Money.of("3.5")));
            catalog.add(new Snack("Ovo Colorido", "a mystery", 24, Money.of("1.25")));
        } catch (DuplicateProductException e) {
            throw new IllegalStateException("two sample products have the same name", e);
        }
    }
}
