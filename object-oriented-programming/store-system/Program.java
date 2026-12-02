import java.util.*;

class Program {

    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int choice;
        Catalog catalog = sampleCatalog();
        ArrayList<Customer> customers = new ArrayList<>();
        ArrayList<Employee> bodegaKeepers = new ArrayList<>();
        Customer auxCust = new Customer("Coltrane", "000.000.000-00", true, "+1-001-709-1967");
        customers.add(auxCust);
        customers.add(new Customer("Charlie Sheen", "123-456-789-10", false, "+1-911-910-9798"));
        customers.add(
                new Customer(
                        "Palindrumus sumurdnilaP", "0123-456-654-3210", true, "+1221-5555-1221"));
        Employee auxEmp =
                new Employee(
                        "Ada Crosby",
                        "Bodegueiro",
                        "+44-20-7946-0963",
                        "000.000.000-00",
                        Money.of("101218.15"),
                        "14/08/1977");
        bodegaKeepers.add(auxEmp);
        bodegaKeepers.add(
                new Employee(
                        "Albert Armstrong",
                        "Bodegueiro",
                        "+49-00-000-00000",
                        "000.000.000-00",
                        Money.of("140418.79"),
                        "06/06/1971"));
        bodegaKeepers.add(
                new Employee(
                        "Alan Martin",
                        "Bodegueiro",
                        "+44-20-1954-1995",
                        "000.000.000-00",
                        Money.of("230619.12"),
                        "25/12/1995"));
        Company bodega = new Company("Bodega do Joãozin", "00.000.000/0001-00", "+55-00 0000-0000");
        ProductsMenu productsMenu = new ProductsMenu(catalog);

        do {
            System.out.print(
                    "\n\n|   Main menu|\n|   1) Products menu.|\n|   2) Customers menu.|\n|   3) Employees menu.|\n|   4) See everything in the store.|\n|   0) Exit|\n\n\n");
            choice = Input.nextInt(in);
            switch (choice) {
                case 1:
                    productsMenu.show();
                    break;
                case 2:
                    auxCust.customerMenu(customers);
                    break;
                case 3:
                    auxEmp.employeesMenu(bodegaKeepers);
                    break;
                case 4:
                    List<Printable> everything = new ArrayList<>();
                    everything.addAll(catalog.products());
                    everything.addAll(customers);
                    everything.addAll(bodegaKeepers);
                    everything.add(bodega);
                    System.out.print(
                            "\n\n|   Everything in the store|\n"
                                    + Printable.table(everything)
                                    + "\n\n");
                    break;
                case 0:
                    System.out.println("\n\n|   Exiting...|\n\n");
                    System.exit(0);
                    break;
                default:
                    System.out.println("\n\n|   Invalid option|\n\n");
            }
        } while (choice != 0);
    }

    /** The products the store starts with. */
    static Catalog sampleCatalog() {
        Catalog catalog = new Catalog();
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
        return catalog;
    }
}
