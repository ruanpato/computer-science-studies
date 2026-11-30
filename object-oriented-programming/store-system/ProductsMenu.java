import java.io.IOException;
import java.nio.file.InvalidPathException;
import java.nio.file.Paths;
import java.util.*;

/**
 * The menu of the products: register, sell, restock, list, show one and price them all. It knows
 * every product only as a {@link Product}; what differs between kinds is decided by the product.
 *
 * <p>This is where the exceptions of the store end: each one becomes a message that says what was
 * not done and why, and the menu goes on.
 */
class ProductsMenu {
    private final Catalog catalog;

    Scanner in = new Scanner(System.in);

    public ProductsMenu(Catalog catalog) {
        this.catalog = catalog;
    }

    public void show() {
        int option;
        do {
            System.out.print(
                    "\n\n|   Products menu|\n|   1) Register a new product.|\n|   2) Sell a product.|\n|   3) Restock a product.|\n|   4) See the data of every registered product.|\n|   5) See the data of one product.|\n|   6) Price every product for a quantity.|\n|   7) Save the price table to a file.|\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
            option = Input.nextInt(in);
            switch (option) {
                case 1:
                    registerProduct();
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
                case 7:
                    savePriceTable();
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

    /**
     * Reads a new product, its kind and then its data, and adds it to the catalog. A kind that does
     * not exist, a value the product refuses or a name already taken leave the catalog as it was.
     */
    public void registerProduct() {
        System.out.print(
                "\n\n|   Kinds of product: 1) Drink, 2) Returnable drink, 3) Snack|\n|   Kind: ");
        int kind = Input.nextInt(in);
        if (kind < 1 || kind > 3) {
            System.out.print("|\n|   There is no kind " + kind + ".|\n\n\n");
            return;
        }
        System.out.print("|\n|   Enter the data of the product:|\n|   Name: ");
        String name = in.nextLine();
        name = in.nextLine();
        try {
            catalog.add(readProduct(kind, name));
            System.out.print("|\n\n\n");
        } catch (InvalidValueException | DuplicateProductException e) {
            System.out.print("|\n|   Product not registered. " + e.getMessage() + "|\n\n\n");
        }
    }

    /**
     * Reads the rest of the data of a product of the kind given and builds it. The kind typed is
     * the only place where the menu tells the kinds apart.
     */
    private Product readProduct(int kind, String name) {
        if (kind == 3) {
            System.out.print("|\n|   Filling: ");
            String filling = in.nextLine();
            int stock = readStock();
            double price = readPrice();
            return new Snack(name, filling, stock, price);
        }
        System.out.print("|\n|   Alcohol content: ");
        String content = in.nextLine();
        System.out.print("|\n|   Quantity (In ml): ");
        double volume = Input.nextDouble(in);
        int stock = readStock();
        double price = readPrice();
        if (kind == 1) {
            return new Drink(name, content, volume, stock, price);
        }
        System.out.print("|\n|   Bottle deposit: $");
        double deposit = Input.nextDouble(in);
        return new ReturnableDrink(name, content, volume, stock, price, deposit);
    }

    private int readStock() {
        System.out.print("|\n|   Quantity in stock: ");
        return Input.nextInt(in);
    }

    private double readPrice() {
        System.out.print("|\n|   Price: $");
        return Input.nextDouble(in);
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
        int quantity = Input.nextInt(in);
        try {
            product.restock(quantity);
            System.out.println("\n\n|   Stock updated|\n\n");
        } catch (InvalidQuantityException e) {
            System.out.print("\n\n|   " + e.getMessage() + "|\n|   Stock not changed.|\n\n\n");
        }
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
        int quantity = Input.nextInt(in);
        try {
            String rule = product.pricingRule();
            String value = Priced.money(product.sell(quantity));
            System.out.print("\n\n|   Total: " + value + " (" + rule + ")|\n|   Sale made.|\n\n\n");
        } catch (InsufficientStockException e) {
            System.out.print(
                    "\n\n|   Less in stock than requested.|\n|   Quantity in stock: "
                            + e.available()
                            + "|\n|   Quantity requested: "
                            + e.requested()
                            + "|\n|   Sale not made.|\n\n\n");
        } catch (InvalidQuantityException e) {
            System.out.print("\n\n|   " + e.getMessage() + "|\n|   Sale not made.|\n\n\n");
        }
    }

    /** Asks for the name of a product and returns it, or says it is missing and returns null. */
    private Product askForProduct() {
        System.out.print("\n|   Enter the name of the product: ");
        String name = in.nextLine();
        name = in.nextLine();
        System.out.println("|\n");
        try {
            return catalog.find(name);
        } catch (UnknownProductException e) {
            System.out.print("\n\n|   " + e.getMessage() + "|\n\n\n");
            return null;
        }
    }

    public void showProducts() {
        List<Product> products = catalog.products();
        for (int i = 0; i < products.size(); i++) {
            System.out.println("\n|   Data of product " + (i + 1) + "|" + products.get(i));
        }
    }

    public void showProduct() {
        System.out.print("\n\n|   Enter the name of the product whose data you want to see: ");
        String name = in.nextLine();
        name = in.nextLine();
        System.out.println("|");
        try {
            System.out.println("\n|   Data of product " + "|" + catalog.find(name));
        } catch (UnknownProductException e) {
            System.out.println("|   " + e.getMessage() + "|");
        }
    }

    /**
     * Saves the price table for the quantity typed in the file named, relative to the folder the
     * program runs in. A file that cannot be written is reported, and the menu goes on.
     */
    public void savePriceTable() {
        System.out.print("\n\n|   Enter the quantity: ");
        int quantity = Input.nextInt(in);
        System.out.print("|\n|   Enter the name of the file: ");
        String name = in.nextLine();
        name = in.nextLine();
        System.out.print("|\n\n");
        try {
            PriceList.save(
                    Paths.get(Require.name("name of the file", name)),
                    catalog.products(),
                    quantity);
            System.out.print("|   Price table saved in " + name + ".|\n\n\n");
        } catch (InvalidValueException e) {
            System.out.print("|   " + e.getMessage() + "|\n|   Nothing was saved.|\n\n\n");
        } catch (InvalidPathException e) {
            System.out.print(
                    "|   "
                            + name
                            + " is not a file name this system accepts.|\n|   Nothing was saved.|\n\n\n");
        } catch (IOException e) {
            System.out.print(
                    "|   Could not write "
                            + name
                            + " ("
                            + e.getClass().getSimpleName()
                            + "). Check that its folder exists and can be written to.|\n\n\n");
        }
    }

    /** Prints what each product would cost for the quantity typed, by the rule of its kind. */
    public void priceProducts() {
        System.out.print("\n\n|   Enter the quantity: ");
        int quantity = Input.nextInt(in);
        System.out.println("|\n");
        try {
            Table table = priceTable(catalog.products(), quantity);
            System.out.println("|   Price of " + quantity + " of each product|");
            System.out.print(table);
        } catch (InvalidQuantityException e) {
            System.out.println("|   " + e.getMessage() + "|");
        }
        System.out.println();
    }

    /**
     * The table of what {@code quantity} units of each item cost, by the rule of its kind.
     *
     * @throws InvalidQuantityException if the quantity is negative
     */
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
