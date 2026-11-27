class Fish extends Animal {
    private String feature;

    public Fish(String name, String feature, int length, double speed) {
        super(name, "Cinzenta", "Mar", length, speed, 0);
        setFeature(feature);
    }

    public void setFeature(String feature) {
        this.feature = feature;
    }

    public String getFeature() { // returns the features of a given fish;
        return this.feature;
    }

    @Override
    public void printData() { // print every piece of data on the screen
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
                        + " m/s\nFeature: "
                        + getFeature());
    }
}
