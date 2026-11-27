class Mammal extends Animal {
    private String food;

    public Mammal(String name, String colour, String food, int length, double speed, int legs) {
        super(name, colour, "Terra", length, speed, legs);
        setFood(food);
    }

    public void setFood(String food) {
        this.food = food;
    }

    public String getFood() {
        return this.food;
    }

    @Override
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
                        + " m/s\nFood: "
                        + getFood());
    }
}
