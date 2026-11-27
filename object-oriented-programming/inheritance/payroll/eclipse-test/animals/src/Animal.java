public class Animal {
    protected String name;
    protected int length;
    protected int legs;
    protected String colour;
    protected String environment;
    protected double speed;

    // Constructor
    public Animal(
            String name, String colour, String environment, int length, double speed, int legs) {
        this.name = name;
        this.colour = colour;
        this.environment = environment;
        this.length = length;
        this.speed = speed;
        this.legs = legs;
    }

    void changeName(String name) {
        this.name = name;
    }

    void changeLength(int length) {
        this.length = length;
    }

    void changeLegs(int legs) {
        this.legs = legs;
    }

    void changeColour(String colour) {
        this.colour = colour;
    }

    void changeEnvironment(String environment) {
        this.environment = environment;
    }

    void changeSpeed(double speed) {
        this.speed = speed;
    }

    void printData() {
        System.out.println("Animal: " + this.name);
        System.out.println("Length: " + this.length + " cm");
        System.out.println("Legs: " + this.legs);
        System.out.println("Colour: " + this.colour);
        System.out.println("Environment: " + this.environment);
        System.out.println("Speed: " + this.speed + " m/s");
    }
}
