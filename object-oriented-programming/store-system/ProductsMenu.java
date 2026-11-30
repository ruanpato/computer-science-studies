import java.text.DecimalFormat;
import java.util.*;

/** The menu of the products: register, sell, restock, list and show one. */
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
                    "\n\n|   Drinks menu|\n|   1) Register a new drink.|\n|   2) Sell a drink.|\n|   3) Restock a drink.|\n|   4) See the data of every registered drink.|\n|   5) See the data of one drink.|\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
            option = in.nextInt();
            switch (option) {
                case 1:
                    products.add(registerDrink());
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

    public Drink registerDrink() {
        String nameDr, contentDr;
        double quantityDr, priceDr;
        int stockDr;
        System.out.print("\n\n|   Enter the data of the drink:|\n|   Name: ");
        nameDr = in.nextLine();
        nameDr = in.nextLine();
        System.out.print("|\n|   Alcohol content: ");
        contentDr = in.nextLine();
        System.out.print("|\n|   Quantity (In ml): ");
        quantityDr = in.nextDouble();
        System.out.print("|\n|   Quantity in stock: ");
        stockDr = in.nextInt();
        System.out.print("|\n|   Price: $");
        priceDr = in.nextDouble();
        System.out.print("|\n\n\n");
        return new Drink(nameDr, contentDr, quantityDr, stockDr, priceDr);
    }

    public void restockProduct() {
        System.out.print("\n|   Enter the name of the drink: ");
        String name = in.nextLine();
        name = in.nextLine();
        System.out.println("|\n");
        Product product = find(name);
        if (product == null) {
            System.out.print("\n\n|   Drink not found.|\n\n\n");
            return;
        }
        System.out.print(
                "\n\n|   Drink found, quantity in stock: "
                        + product.stock()
                        + "|\nWhat quantity is requested: ");
        product.restock(in.nextInt());
        System.out.println("\n\n|   Stock updated|\n\n");
    }

    public void sellProduct() {
        System.out.print("\n|   Enter the name of the drink: ");
        String name = in.nextLine();
        name = in.nextLine();
        System.out.println("|\n");
        Product product = find(name);
        if (product == null) {
            System.out.print("\n\n|   Drink not found.|\n\n\n");
            return;
        }
        System.out.print(
                "\n\n|   Drink found, quantity in stock: "
                        + product.stock()
                        + "|\nWhat quantity is requested: ");
        int quantity = in.nextInt();
        if (product.checkStock(quantity)) {
            String value = new DecimalFormat("0.##").format(product.sell(quantity));
            System.out.print("\n\n|   Total: " + value + "|\n|   Sale made.|\n\n\n");
        } else {
            System.out.print(
                    "\n\n|   Less in stock than requested.|\n|   Quantity in stock: "
                            + product.stock()
                            + "|\n|   Quantity requested: "
                            + quantity
                            + "|\n|   Sale not made.|\n\n\n");
        }
    }

    public void showProducts() {
        for (int i = 0; i < products.size(); i++) {
            System.out.println("\n|   Data of drink " + (i + 1) + "|" + products.get(i));
        }
    }

    public void showProduct() {
        System.out.print("\n\n|   Enter the name of the drink whose data you want to see: ");
        String name = in.nextLine();
        name = in.nextLine();
        System.out.println("|");
        Product product = find(name);
        if (product == null) {
            System.out.println("|   Drink not found.|");
        } else {
            System.out.println("\n|   Data of drink " + "|" + product);
        }
    }
}
