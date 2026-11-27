import java.text.DecimalFormat;
import java.util.*;

class Drink {
    public String drinkName;
    public String drinkAlcoholContent;
    public double drinkQuantity; // In ml
    public int drinkStock;
    public double price;

    Scanner in = new Scanner(System.in);

    public Drink(
            String drinkName,
            String drinkAlcoholContent,
            double drinkQuantity,
            int drinkStock,
            double price) {
        this.drinkName = drinkName;
        this.drinkAlcoholContent = drinkAlcoholContent;
        this.drinkQuantity = drinkQuantity;
        this.drinkStock = drinkStock;
        this.price = price;
    }

    public boolean checkStock(int amount) {
        if (amount > this.drinkStock) return false;
        else return true;
    }

    public void drinksMenu(ArrayList<Drink> drinks) {
        int option;
        do {
            System.out.print(
                    "\n\n|   Drinks menu|\n|   1) Register a new drink.|\n|   2) Sell a drink.|\n|   3) Restock a drink.|\n|   4) See the data of every registered drink.|\n|   5) See the data of one drink.|\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
            option = in.nextInt();
            switch (option) {
                case 1:
                    drinks.add(registerDrink());
                    break;
                case 2:
                    sellDrink(drinks);
                    break;
                case 3:
                    buyDrink(drinks);
                    break;
                case 4:
                    showDrinks(drinks);
                    break;
                case 5:
                    showDrink(drinks);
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

    public void buyDrink(ArrayList<Drink> drinks) {
        String name;
        int i, quantity, find = 0;
        System.out.print("\n|   Enter the name of the drink: ");
        name = in.nextLine();
        name = in.nextLine();
        System.out.println("|\n");
        for (i = 0; i < drinks.size(); i++) {
            Drink aux = drinks.get(i);
            if (aux.drinkName.equals(name)) {
                find++;
                System.out.print(
                        "\n\n|   Drink found, quantity in stock: "
                                + aux.drinkStock
                                + "|\nWhat quantity is requested: ");
                quantity = in.nextInt();
                aux.drinkStock += quantity;
                System.out.println("\n\n|   Stock updated|\n\n");
            }
        }
        if (find == 0) System.out.print("\n\n|   Drink not found.|\n\n\n");
    }

    public void sellDrink(ArrayList<Drink> drinks) {
        String name;
        int i, quantity, find = 0;
        System.out.print("\n|   Enter the name of the drink: ");
        name = in.nextLine();
        name = in.nextLine();
        System.out.println("|\n");
        for (i = 0; i < drinks.size(); i++) {
            Drink aux = drinks.get(i);
            if (aux.drinkName.equals(name)) {
                find++;
                System.out.print(
                        "\n\n|   Drink found, quantity in stock: "
                                + aux.drinkStock
                                + "|\nWhat quantity is requested: ");
                quantity = in.nextInt();
                if (aux.checkStock(quantity)) {
                    DecimalFormat auxFormatValue = new DecimalFormat("0.##");
                    String value = auxFormatValue.format((aux.price * quantity));
                    aux.drinkStock -= quantity;
                    System.out.print("\n\n|   Total: " + value + "|\n|   Sale made.|\n\n\n");
                } else {
                    System.out.print(
                            "\n\n|   Less in stock than requested.|\n|   Quantity in stock: "
                                    + aux.drinkStock
                                    + "|\n|   Quantity requested: "
                                    + quantity
                                    + "|\n|   Sale not made.|\n\n\n");
                    break;
                }
            }
        }
        if (find == 0) System.out.print("\n\n|   Drink not found.|\n\n\n");
    }

    public String toString() {
        return "\n|   Name: "
                + this.drinkName
                + "|\n|   Alcohol content: "
                + this.drinkAlcoholContent
                + "%|\n|   Quantity: "
                + this.drinkQuantity
                + "ml|\n|   Price: "
                + this.price
                + "|\n|   Quantity in stock: "
                + this.drinkStock
                + "|\n";
    }

    public void showDrinks(ArrayList<Drink> drinks) {
        int i;
        for (i = 0; i < drinks.size(); i++) {
            Drink aux = drinks.get(i);
            String data = aux.toString();
            System.out.println("\n|   Data of drink " + (i + 1) + "|" + data);
        }
    }

    public void showDrink(ArrayList<Drink> drinks) { // search by cnpj
        int find = 0, i;
        String nameDr;
        System.out.print("\n\n|   Enter the name of the drink whose data you want to see: ");
        nameDr = in.nextLine();
        nameDr = in.nextLine();
        System.out.println("|");
        for (i = 0; i < drinks.size(); i++) {
            Drink aux = drinks.get(i);
            if (aux.drinkName.equals(nameDr)) {
                String data = aux.toString();
                System.out.println("\n|   Data of drink " + "|" + data);
                find++;
            } else {

            }
        }
        if (find == 0) System.out.println("|   Drink not found.|");
    }
}
