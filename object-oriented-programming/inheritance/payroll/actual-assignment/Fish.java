public class Fish extends Animal {
    private String feature;

    public Fish(String name, String feature, int length, double speed) {
        super(name, "cinzenta", "mar", length, speed, 0);
        this.feature = feature;
    }

    void changeFeature(String feature) {
        this.feature = feature;
    }

    // returns the features of a given fish;
    String feature() {
        return this.feature;
    }

    // Print data
    void printData() {
        System.out.println("Animal: " + this.name);
        System.out.println("Length: " + this.length + " cm");
        System.out.println("Legs: " + this.legs);
        System.out.println("Colour: " + this.colour);
        System.out.println("Environment: " + this.environment);
        System.out.println("Speed: " + this.speed + " m/s");
        System.out.println("Feature: " + this.feature);
    }
}
