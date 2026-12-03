import java.util.List;
import java.util.Scanner;

/** The menu of the sales: every sale, their totals and the products that no sale has. */
class SalesMenu {
    private final Store store;
    private final Scanner in;

    public SalesMenu(Store store, Scanner in) {
        this.store = store;
        this.in = in;
    }

    public void show() {
        int option;
        do {
            System.out.print(
                    "\n\n"
                            + Line.title("Sales menu")
                            + "\n|   1) See every sale.|\n|   2) Report the totals per product.|\n|   3) Report the totals per kind.|\n|   4) Report the totals per day.|\n|   5) See the largest sales.|\n|   6) See the products that nobody bought.|\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
            option = Input.nextInt(in);
            switch (option) {
                case 1:
                    showSales();
                    break;
                case 2:
                    reportTotals();
                    break;
                case 3:
                    reportKinds();
                    break;
                case 4:
                    reportDays();
                    break;
                case 5:
                    showLargest();
                    break;
                case 6:
                    showNeverSold();
                    break;
                case 0:
                    break;
                case 1938:
                    MainMenu.exit();
                    break;
                default:
                    System.out.println("\n\n" + Line.problem("Invalid option") + "\n\n");
            }
        } while (option != 0);
    }

    public void showSales() {
        print("Every sale", SalesReport.everySale(store.sales()));
    }

    public void reportTotals() {
        print("Totals per product", SalesReport.table(store.sales()));
    }

    public void reportKinds() {
        print("Totals per kind", SalesReport.table("Kind", SalesReport.byKind(store.sales())));
    }

    public void reportDays() {
        print("Totals per day", SalesReport.table("Day", SalesReport.byDay(store.sales())));
    }

    /** Prints as many of the largest sales as the number typed. */
    public void showLargest() {
        System.out.print("\n\n|   How many sales: ");
        int count = Input.nextInt(in);
        System.out.print("|");
        try {
            List<Sale> largest = SalesReport.largest(store.sales(), count);
            print("Largest sales", SalesReport.everySale(largest));
        } catch (InvalidQuantityException e) {
            System.out.print("\n\n" + Line.problem(e.getMessage()) + "\n\n\n");
        }
    }

    /** Prints the products in stock that no sale has, or says that every one was sold. */
    public void showNeverSold() {
        List<Product> products = SalesReport.neverSold(store.sales(), store.catalog().products());
        System.out.print(
                "\n\n"
                        + (products.isEmpty()
                                ? Line.done("Every product in stock was sold at least once.")
                                : Line.title("Products that nobody bought")
                                        + "\n"
                                        + SalesReport.stockTable(products))
                        + "\n\n");
    }

    /** Prints a table about the sales, or says that there is nothing to show yet. */
    private void print(String title, Table table) {
        List<Sale> sales = store.sales();
        if (sales.isEmpty()) {
            System.out.print(
                    "\n\n"
                            + Line.problem(
                                    "No sale yet. Option 2 of the products menu sells a product.")
                            + "\n\n\n");
            return;
        }
        System.out.print("\n\n" + Line.title(title) + "\n" + table + "\n\n");
    }
}
