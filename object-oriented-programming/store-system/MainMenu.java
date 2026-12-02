import java.util.Scanner;

/** The main menu: it leads to the other menus and lists everything in the store. */
class MainMenu {
    private Store store;
    private final Scanner in;

    public MainMenu(Store store, Scanner in) {
        this.store = store;
        this.in = in;
    }

    public void show() {
        int choice;
        do {
            System.out.print(
                    "\n\n"
                            + Line.title("Main menu")
                            + "\n|   1) Products menu.|\n|   2) Customers menu.|\n|   3) Employees menu.|\n|   4) See everything in the store.|\n|   5) Sales menu.|\n|   6) Files menu.|\n|   0) Exit|\n\n\n");
            choice = Input.nextInt(in);
            switch (choice) {
                case 1:
                    new ProductsMenu(store, in).show();
                    break;
                case 2:
                    new CustomersMenu(store, in).show();
                    break;
                case 3:
                    new EmployeesMenu(store, in).show();
                    break;
                case 4:
                    System.out.print(
                            "\n\n"
                                    + Line.title("Everything in the store")
                                    + "\n"
                                    + Printable.table(store.everything())
                                    + "\n\n");
                    break;
                case 5:
                    new SalesMenu(store, in).show();
                    break;
                case 6:
                    store = new FilesMenu(store, in).show();
                    break;
                case 0:
                    exit();
                    break;
                default:
                    System.out.println("\n\n" + Line.problem("Invalid option") + "\n\n");
            }
        } while (choice != 0);
    }

    /** Closes the program, from any menu. */
    static void exit() {
        System.out.println("\n\n|   Exiting...|\n\n");
        System.exit(0);
    }
}
