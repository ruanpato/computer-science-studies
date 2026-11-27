class Animal {
    private String name;
    private int length;
    private String colour;
    private String environment;
    private double speed;
    private int legs;

    public Animal(
            String name, String colour, String environment, int length, double speed, int legs) {
        setName(name);
        setColour(colour);
        setEnvironment(environment);
        setLength(length);
        setSpeed(speed);
        setLegs(legs);
    }

    public void setName(String name) {
        this.name = name;
    }

    public void setColour(String colour) {
        this.colour = colour;
    }

    public void setEnvironment(String environment) {
        this.environment = environment;
    }

    public void setLength(int length) {
        this.length = length;
    }

    public void setSpeed(double speed) {
        this.speed = speed;
    }

    public void setLegs(int legs) {
        this.legs = legs;
    }

    public String getName() {
        return this.name;
    }

    public int getLength() {
        return this.length;
    }

    public int getLegs() {
        return this.legs;
    }

    public String getColour() {
        return this.colour;
    }

    public String getEnvironment() {
        return this.environment;
    }

    public double getSpeed() {
        return this.speed;
    }

    public void printData() {
        System.out.println(
                "Animal: "
                        + getName()
                        + "\nLength: "
                        + getLength()
                        + " cm\nLegs: "
                        + getLegs()
                        + "\nColour: "
                        + getColour()
                        + "\nEnvironment: "
                        + getEnvironment()
                        + "\nSpeed: "
                        + getSpeed()
                        + " m/s");
    }
}
