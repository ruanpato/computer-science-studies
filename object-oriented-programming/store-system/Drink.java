/** A drink: a product with an alcohol content and the volume of one bottle. */
class Drink extends Product {
    private final String alcoholContent;
    private final double volume; // In ml

    public Drink(String name, String alcoholContent, double volume, int stock, double price) {
        super(name, price, stock);
        this.alcoholContent = alcoholContent;
        this.volume = Require.positive("volume", volume);
    }

    @Override
    public String kind() {
        return "Drink";
    }

    @Override
    public String summary() {
        return alcoholContent + "% alcohol, " + volume + " ml, " + stock() + " in stock";
    }

    @Override
    protected String details() {
        return "|   Alcohol content: " + alcoholContent + "%|\n|   Quantity: " + volume + "ml|\n";
    }
}
