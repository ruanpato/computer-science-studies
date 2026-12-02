import java.util.List;
import java.util.Scanner;

/** The menu of the customers: register, list and change who can buy on credit. */
class CustomersMenu {
    private final List<Customer> customers;
    private final Scanner in;

    public CustomersMenu(Store store, Scanner in) {
        this.customers = store.customers();
        this.in = in;
    }

    public void show() {
        int option;
        do {
            System.out.print(
                    "\n\n"
                            + Line.title("Customers menu")
                            + "\n|   1) Register a customer.|\n|   2) See every customer.|\n|   3) Change how reliable a customer is\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
            option = Input.nextInt(in);
            switch (option) {
                case 1:
                    registerCustomer();
                    break;
                case 2:
                    showCustomers();
                    break;
                case 3:
                    changeReliability();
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

    /** Reads a new customer and adds them, unless a value typed breaks a rule of the class. */
    public void registerCustomer() {
        try {
            customers.add(readCustomer());
        } catch (InvalidValueException e) {
            System.out.print(
                    "|\n" + Line.problem("Customer not registered. " + e.getMessage()) + "\n\n");
        }
    }

    private Customer readCustomer() {
        System.out.print("\n|   Enter the data of the new customer:|\n|   Name: ");
        String name = Input.lineAfterNumber(in);
        System.out.print("|\n|   CPF: ");
        String cpf = in.nextLine();
        System.out.print("|\n|   Phone: ");
        String phone = in.nextLine();
        System.out.print(
                "|\n|   Can the customer buy on credit(1 for yes or any other number for no):");
        boolean reliability = Input.nextInt(in) == 1;
        return new Customer(name, cpf, reliability, phone);
    }

    public void showCustomers() {
        for (int i = 0; i < customers.size(); i++) {
            System.out.println("\n|   Data of customer " + (i + 1) + "|" + customers.get(i));
        }
    }

    public void changeReliability() {
        System.out.print(
                "\n\n|   Enter the name of the customer to change how much you trust them: ");
        String name = Input.lineAfterNumber(in);
        System.out.print("|\n\n\n");
        for (Customer customer : customers) {
            if (customer.customerName.equals(name)) {
                showCustomersNamed(name);
                customer.customerReliability = !customer.customerReliability;
                System.out.println(
                        "\n\n|   Now the customer "
                                + (customer.customerReliability ? "can" : "can no longer")
                                + " buy on credit.\n");
                showCustomersNamed(name);
                return;
            }
        }
        System.out.println(Line.problem("Customer not found."));
    }

    private void showCustomersNamed(String name) {
        for (Customer customer : customers) {
            if (customer.customerName.equals(name)) {
                System.out.println("\n|   Data of customer " + "|" + customer);
            }
        }
    }
}
