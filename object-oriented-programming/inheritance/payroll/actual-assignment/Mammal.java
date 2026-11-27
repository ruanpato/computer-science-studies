public class Mammal extends Animal {
    private String food;

    public Mammal(String name, String colour, String food, int length, double speed, int legs) {
        super(name, colour, "Terra", length, speed, legs);
        this.food = food;
    }

    void changeFood(String food) {
        this.food = food;
    }

    // returns the food of a given bear
    String food() {
        return this.food;
    }

    // print every piece of data on the screen
    void printData() {
        System.out.println("Animal: " + this.name);
        System.out.println("Length: " + this.length + " cm");
        System.out.println("Legs: " + this.legs);
        System.out.println("Colour: " + this.colour);
        System.out.println("Environment: " + this.environment);
        System.out.println("Speed: " + this.speed + " m/s");
        System.out.println("Food: " + this.food);
    }
}
