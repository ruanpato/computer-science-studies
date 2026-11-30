import java.util.*;

/**
 * The menu of the products: register, sell, restock, list, show one and price them all. It knows
 * every product only as a {@link Product}; what differs between kinds is decided by the product.
 */
class ProductsMenu {
    private final List<Product> products;

    Scanner in = new Scanner(System.in);

    public ProductsMenu(List<Product> products) {
        this.products = products;
    }

    public void show() {
        int option;
        do {
            System.out.print(
                    "\n\n|   Products menu|\n|   1) Register a new product.|\n|   2) Sell a product.|\n|   3) Restock a product.|\n|   4) See the data of every registered product.|\n|   5) See the data of one product.|\n|   6) Price every product for a quantity.|\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
            option = in.nextInt();
            switch (option) {
                case 1:
                    Product product = registerProduct();
                    if (product != null) {
                        products.add(product);
                    }
                    break;
                case 2:
                    sellProduct();
                    break;
                case 3:
                    restockProduct();
                    break;
                case 4:
                    showProducts();
                    break;
                case 5:
                    showProduct();
                    break;
                case 6:
                    priceProducts();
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

    /** The first product with the name given, or null if there is none. */
    public Product find(String name) {
        for (Product product : products) {
            if (product.name().equals(name)) {
                return product;
            }
        }
        return null;
    }

    /**
     * Reads a new product: its kind, then its data. The kind typed is the only place where the menu
     * tells the kinds apart. Returns null for a kind that does not exist.
     */
    public Product registerProduct() {
        System.out.print(
                "\n\n|   Kinds of product: 1) Drink, 2) Returnable drink, 3) Snack|\n|   Kind: ");
        int kind = in.nextInt();
        if (kind < 1 || kind > 3) {
            System.out.print("|\n|   There is no kind " + kind + ".|\n\n\n");
            return null;
        }
        System.out.print("|\n|   Enter the data of the product:|\n|   Name: ");
        String name = in.nextLine();
        name = in.nextLine();
        if (kind == 3) {
            System.out.print("|\n|   Filling: ");
            String filling = in.nextLine();
            int stock = readStock();
            double price = readPrice();
            System.out.print("|\n\n\n");
            return new Snack(name, filling, stock, price);
        }
        System.out.print("|\n|   Alcohol content: ");
        String content = in.nextLine();
        System.out.print("|\n|   Quantity (In ml): ");
        double volume = in.nextDouble();
        int stock = readStock();
        double price = readPrice();
        if (kind == 1) {
            System.out.print("|\n\n\n");
            return new Drink(name, content, volume, stock, price);
        }
        System.out.print("|\n|   Bottle deposit: $");
        double deposit = in.nextDouble();
        System.out.print("|\n\n\n");
        return new ReturnableDrink(name, content, volume, stock, price, deposit);
    }

    private int readStock() {
        System.out.print("|\n|   Quantity in stock: ");
        return in.nextInt();
    }

    private double readPrice() {
        System.out.print("|\n|   Price: $");
        return in.nextDouble();
    }

    public void restockProduct() {
        Product product = askForProduct();
        if (product == null) {
            return;
        }
        System.out.print(
                "\n\n|   Product found, quantity in stock: "
                        + product.stock()
                        + "|\nWhat quantity is requested: ");
        product.restock(in.nextInt());
        System.out.println("\n\n|   Stock updated|\n\n");
    }

    public void sellProduct() {
        Product product = askForProduct();
        if (product == null) {
            return;
        }
        System.out.print(
                "\n\n|   Product found, quantity in stock: "
                        + product.stock()
                        + "|\nWhat quantity is requested: ");
        int quantity = in.nextInt();
        if (product.checkStock(quantity)) {
            String rule = product.pricingRule();
            String value = Priced.money(product.sell(quantity));
            System.out.print("\n\n|   Total: " + value + " (" + rule + ")|\n|   Sale made.|\n\n\n");
        } else {
            System.out.print(
                    "\n\n|   Less in stock than requested.|\n|   Quantity in stock: "
                            + product.stock()
                            + "|\n|   Quantity requested: "
                            + quantity
                            + "|\n|   Sale not made.|\n\n\n");
        }
    }

    /** Asks for the name of a product and returns it, or says it is missing and returns null. */
    private Product askForProduct() {
        System.out.print("\n|   Enter the name of the product: ");
        String name = in.nextLine();
        name = in.nextLine();
        System.out.println("|\n");
        Product product = find(name);
        if (product == null) {
            System.out.print("\n\n|   Product not found.|\n\n\n");
        }
        return product;
    }

    public void showProducts() {
        for (int i = 0; i < products.size(); i++) {
            System.out.println("\n|   Data of product " + (i + 1) + "|" + products.get(i));
        }
    }

    public void showProduct() {
        System.out.print("\n\n|   Enter the name of the product whose data you want to see: ");
        String name = in.nextLine();
        name = in.nextLine();
        System.out.println("|");
        Product product = find(name);
        if (product == null) {
            System.out.println("|   Product not found.|");
        } else {
            System.out.println("\n|   Data of product " + "|" + product);
        }
    }

    /** Prints what each product would cost for the quantity typed, by the rule of its kind. */
    public void priceProducts() {
        System.out.print("\n\n|   Enter the quantity: ");
        int quantity = in.nextInt();
        System.out.println("|\n");
        System.out.println("|   Price of " + quantity + " of each product|");
        System.out.print(priceTable(products, quantity));
        System.out.println();
    }

    /** The table of what {@code quantity} units of each item cost, by the rule of its kind. */
    public static Table priceTable(List<? extends Product> items, int quantity) {
        Table table = new Table(true, "Kind", "Name", "Rule", "Total");
        for (Product item : items) {
            table.add(
                    item.kind(),
                    item.name(),
                    item.pricingRule(),
                    Priced.money(item.priceFor(quantity)));
        }
        return table;
    }
}
