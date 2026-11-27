public class Person {
    protected int age;
    protected String name;

    public Person(String name, int age) {
        this.age = age;
        this.name = name;
    }

    @Override
    public String toString() {
        return "Age: " + this.age + " Name: " + this.name;
    }

    public void compareAgeWith(Person pp) {
        if (this.age > pp.age) System.out.println(this.name + " is older!");
        else System.out.println(pp.name + " is older!");
    }
}
