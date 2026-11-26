public final class Greeting {
    private Greeting() {}

    public static String hello(String name) {
        return "hello from " + name;
    }

    public static void main(String[] args) {
        System.out.println(hello("Java " + Runtime.version().feature()));
    }
}
