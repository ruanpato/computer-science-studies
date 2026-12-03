import java.util.Arrays;
import java.util.List;
import java.util.Scanner;

/**
 * The menu of the products: register, sell, restock, list, show one and price them all. It knows
 * every product only as a {@link Product}; what differs between kinds is decided by the product.
 *
 * <p>This is where the exceptions of the store end: each one becomes a message that says what was
 * not done and why, and the menu goes on.
 */
class ProductsMenu {
    /** The prices the store can have, in the order the menu numbers them. */
    private static final List<PricingPolicy> PRICES =
            Arrays.asList(new RegularPrices(), new PercentOff("Happy hour", 20), new NoCoins());

    private final Store store;
    private final Catalog catalog;
    private final StockLog stockLog;
    private final Scanner in;

    public ProductsMenu(Store store, StockLog stockLog, Scanner in) {
        this.store = store;
        this.catalog = store.catalog();
        this.stockLog = stockLog;
        this.in = in;
    }

    public void show() {
        int option;
        do {
            System.out.print(
                    "\n\n"
                            + Line.title("Products menu")
                            + "\n|   1) Register a new product.|\n|   2) Sell a product.|\n|   3) Restock a product.|\n|   4) See the data of every registered product.|\n|   5) See the data of one product.|\n|   6) Price every product for a quantity.|\n|   7) Save the price table to a file.|\n|   8) Choose the prices of the day.|\n|   9) See the stock changes.|\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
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
                case 8:
                    choosePrices();
                    break;
                case 9:
                    showStockChanges();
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

    /**
     * Reads a new product, its kind and then its data, and adds it to the catalog. A kind that does
     * not exist, a value the product refuses or a name already taken leave the catalog as it was.
     */
    public void registerProduct() {
        System.out.print(
                "\n\n|   Kinds of product: 1) Drink, 2) Returnable drink, 3) Snack|\n|   Kind: ");
        int kind = Input.nextInt(in);
        if (kind < 1 || kind > 3) {
            System.out.print("|\n" + Line.problem("There is no kind " + kind + ".") + "\n\n\n");
            return;
        }
        System.out.print("|\n|   Enter the data of the product:|\n|   Name: ");
        String name = Input.lineAfterNumber(in);
        try {
            catalog.add(readProduct(kind, name));
            System.out.print("|\n\n\n");
        } catch (InvalidValueException | DuplicateProductException e) {
            System.out.print(
                    "|\n" + Line.problem("Product not registered. " + e.getMessage()) + "\n\n\n");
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
            Money price = readPrice();
            return new Snack(name, filling, stock, price);
        }
        System.out.print("|\n|   Alcohol content: ");
        String content = in.nextLine();
        System.out.print("|\n|   Quantity (In ml): ");
        double volume = Input.nextDouble(in);
        int stock = readStock();
        Money price = readPrice();
        if (kind == 1) {
            return new Drink(name, content, volume, stock, price);
        }
        System.out.print("|\n|   Bottle deposit: $");
        Money deposit = Input.nextMoney(in);
        return new ReturnableDrink(name, content, volume, stock, price, deposit);
    }

    private int readStock() {
        System.out.print("|\n|   Quantity in stock: ");
        return Input.nextInt(in);
    }

    private Money readPrice() {
        System.out.print("|\n|   Price: $");
        return Input.nextMoney(in);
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
            System.out.println("\n\n" + Line.done("Stock updated") + "\n\n");
        } catch (InvalidQuantityException e) {
            System.out.print(
                    "\n\n" + Line.problem(e.getMessage()) + "\n|   Stock not changed.|\n\n\n");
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
            Sale sale = store.sell(product.name(), quantity);
            System.out.print(
                    "\n\n|   Total: "
                            + sale.total()
                            + " ("
                            + sale.rule()
                            + ")|\n"
                            + Line.done("Sale made.")
                            + "\n\n\n");
        } catch (InsufficientStockException e) {
            System.out.print(
                    "\n\n"
                            + Line.problem("Less in stock than requested.")
                            + "\n|   Quantity in stock: "
                            + e.available()
                            + "|\n|   Quantity requested: "
                            + e.requested()
                            + "|\n|   Sale not made.|\n\n\n");
        } catch (UnknownProductException | InvalidQuantityException e) {
            System.out.print("\n\n" + Line.problem(e.getMessage()) + "\n|   Sale not made.|\n\n\n");
        }
    }

    /** Asks for the name of a product and returns it, or says it is missing and returns null. */
    private Product askForProduct() {
        System.out.print("\n|   Enter the name of the product: ");
        String name = Input.lineAfterNumber(in);
        System.out.println("|\n");
        try {
            return catalog.find(name);
        } catch (UnknownProductException e) {
            System.out.print("\n\n" + Line.problem(e.getMessage()) + "\n\n\n");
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
        String name = Input.lineAfterNumber(in);
        System.out.println("|");
        try {
            System.out.println("\n|   Data of product " + "|" + catalog.find(name));
        } catch (UnknownProductException e) {
            System.out.println(Line.problem(e.getMessage()));
        }
    }

    /** Saves the price table for the quantity typed in the file named. */
    public void savePriceTable() {
        System.out.print("\n\n|   Enter the quantity: ");
        int quantity = Input.nextInt(in);
        System.out.print("|\n");
        FileQuestion.write(
                in,
                "Price table",
                file -> PriceList.save(file, catalog.products(), quantity, store.prices()));
    }

    /**
     * Prints the sales and the restocks made since the store was opened, or says there are none.
     */
    public void showStockChanges() {
        if (stockLog.changes().isEmpty()) {
            System.out.print(
                    "\n\n"
                            + Line.problem("No stock change yet. Options 2 and 3 change the stock.")
                            + "\n\n\n");
            return;
        }
        System.out.print("\n\n" + Line.title("Stock changes") + "\n" + stockLog.table() + "\n\n");
    }

    /** Puts the prices typed in the place of the ones the store has, from the next sale on. */
    public void choosePrices() {
        System.out.print("\n\n|   Prices today: " + store.prices().title() + "|\n|   Choose:");
        for (int i = 0; i < PRICES.size(); i++) {
            System.out.print((i == 0 ? " " : "; ") + (i + 1) + ") " + PRICES.get(i).title());
        }
        System.out.print("|\n|   Prices: ");
        int number = Input.nextInt(in);
        if (number < 1 || number > PRICES.size()) {
            System.out.print(
                    "|\n"
                            + Line.problem("There are no prices " + number + ".")
                            + "\n|   Prices not changed.|\n\n\n");
            return;
        }
        store.changePrices(PRICES.get(number - 1));
        System.out.print(
                "|\n" + Line.done("Prices changed: " + store.prices().title() + ".") + "\n\n\n");
    }

    /** Prints what each product would cost for the quantity typed, by the prices of the day. */
    public void priceProducts() {
        System.out.print("\n\n|   Enter the quantity: ");
        int quantity = Input.nextInt(in);
        System.out.println("|\n");
        try {
            Table table = PriceList.table(catalog.products(), quantity, store.prices());
            System.out.println(Line.title("Price of " + quantity + " of each product"));
            System.out.print(table);
        } catch (InvalidQuantityException e) {
            System.out.println(Line.problem(e.getMessage()));
        }
        System.out.println();
    }
}
