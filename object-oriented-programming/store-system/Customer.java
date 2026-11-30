import java.util.*;

class Customer implements Printable {
    public String customerName;
    public String customerCpf;
    public boolean customerReliability;
    public String customerPhone;

    Scanner in = new Scanner(System.in);

    public Customer(
            String customerName,
            String customerCpf,
            boolean customerReliability,
            String customerPhone) {
        this.customerName = Require.name("name of a customer", customerName);
        this.customerCpf = customerCpf;
        this.customerReliability = customerReliability;
        this.customerPhone = customerPhone;
    }

    @Override
    public String kind() {
        return "Customer";
    }

    @Override
    public String name() {
        return customerName;
    }

    @Override
    public String summary() {
        return customerReliability ? "buys on credit" : "pays up front";
    }

    public String toString() {
        String auxCredit = (this.customerReliability == true) ? "Yes" : "No";
        return "\n|   Name: "
                + this.customerName
                + "|\n|   CPF: "
                + this.customerCpf
                + "|\n|   On credit: "
                + auxCredit
                + "|\n|   Phone: "
                + this.customerPhone
                + "|\n";
    }

    public void showCustomers(ArrayList<Customer> customers) {
        int i;
        for (i = 0; i < customers.size(); i++) {
            Customer aux = customers.get(i);
            String data = aux.toString();
            System.out.println("\n|   Data of customer " + (i + 1) + "|" + data);
        }
    }

    public void showCustomer(String nameCu, ArrayList<Customer> customers) { // search by cnpj
        int find = 0, i;
        for (i = 0; i < customers.size(); i++) {
            Customer aux = customers.get(i);
            if (aux.customerName.equals(nameCu)) {
                String data = aux.toString();
                System.out.println("\n|   Data of customer " + "|" + data);
                find++;
            } else {

            }
        }
        if (find == 0) System.out.println("|   Customer not found.|");
    }

    public void customerMenu(ArrayList<Customer> customers) {
        int option;
        do {
            System.out.print(
                    "\n\n|   Customers menu|\n|   1) Register a customer.|\n|   2) See every customer.|\n|   3) Change how reliable a customer is\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
            option = Input.nextInt(in);
            switch (option) {
                case 1:
                    try {
                        customers.add(addCustomer(customers));
                    } catch (InvalidValueException e) {
                        System.out.print(
                                "|\n|   Customer not registered. " + e.getMessage() + "|\n\n");
                    }
                    break;
                case 2:
                    showCustomers(customers);
                    break;
                case 3:
                    changeReliability(customers);
                    break;
                case 0:
                    break;
                case 1938:
                    System.out.println("\n\n|   Exiting...|\n\n");
                    System.exit(0);
                    break;
                default:
                    System.out.println("\n\n|   Invalid option|\n\n");
            }
        } while (option != 0);
    }

    public Customer addCustomer(ArrayList<Customer> customers) {
        String customerName, customerCpf, customerPhone;
        int customerBoolean;
        boolean customerReliability;
        System.out.print("\n|   Enter the data of the new customer:|\n|   Name: ");
        customerName = in.nextLine();
        customerName = in.nextLine();
        System.out.print("|\n|   CPF: ");
        customerCpf = in.nextLine();
        System.out.print("|\n|   Phone: ");
        customerPhone = in.nextLine();
        System.out.print(
                "|\n|   Can the customer buy on credit(1 for yes or any other number for no):");
        customerBoolean = Input.nextInt(in);
        customerReliability = (customerBoolean == 1) ? true : false;
        return (new Customer(customerName, customerCpf, customerReliability, customerPhone));
    }

    public void changeReliability(ArrayList<Customer> customers) {
        int find = 0, i;
        String nameCu;
        System.out.print(
                "\n\n|   Enter the name of the customer to change how much you trust them: ");
        nameCu = in.nextLine();
        nameCu = in.nextLine();
        System.out.print("|\n\n\n");
        for (i = 0; i < customers.size(); i++) {
            Customer aux = customers.get(i);
            if (aux.customerName.equals(nameCu)) {
                showCustomer(nameCu, customers);
                aux.customerReliability = (aux.customerReliability == true) ? false : true;
                System.out.println(
                        "\n\n|   Now the customer "
                                + ((aux.customerReliability == true) ? "can" : "can no longer")
                                + " buy on credit.\n");
                showCustomer(nameCu, customers);
                find++;
                break;
            } else {

            }
        }
        if (find == 0) System.out.println("|   Customer not found.|");
    }
}
