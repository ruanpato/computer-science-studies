import java.util.Scanner;

/** The values of a new product as someone types them, each one after its question. */
final class ProductQuestions implements ProductData {
    private final Scanner in;
    private boolean afterNumber;

    /** Goes on from the start of a line. */
    ProductQuestions(Scanner in) {
        this.in = in;
    }

    @Override
    public String text(String question) {
        ask(question + ": ");
        String text = afterNumber ? Input.lineAfterNumber(in) : in.nextLine();
        afterNumber = false;
        return text;
    }

    @Override
    public double measure(String question, String name) {
        askForNumber(question + ": ");
        return Input.nextDouble(in);
    }

    @Override
    public Money money(String question) {
        askForNumber(question + ": $");
        return Input.nextMoney(in);
    }

    @Override
    public int stock() {
        askForNumber("Quantity in stock: ");
        return Input.nextInt(in);
    }

    @Override
    public Money price() {
        return money("Price");
    }

    private void askForNumber(String question) {
        ask(question);
        afterNumber = true;
    }

    private static void ask(String question) {
        System.out.print("|\n|   " + question);
    }
}
