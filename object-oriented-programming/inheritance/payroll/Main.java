public class Main {
    public static void main(String[] args) {

        Person person = new Person("Priscila", 15);
        System.out.println(person);

        User person2 = new User("Pedro", 18, 12345, "[removed]");
        System.out.println(person2);

        person2.compareAgeWith(person);
        person2.access("[removed]", 12345);
    }
}
