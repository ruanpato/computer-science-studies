import java.util.NoSuchElementException;
import java.util.Scanner;

/** Starts the store with its sample data and shows the main menu. */
class Program {

    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        try {
            new MainMenu(SampleStore.create(), in).show();
        } catch (NoSuchElementException e) {
            if (in.hasNextLine()) {
                throw e;
            }
            System.out.print(
                    "\n\n" + Line.problem("The input ended before the program was closed."));
            MainMenu.exit();
        }
    }
}
