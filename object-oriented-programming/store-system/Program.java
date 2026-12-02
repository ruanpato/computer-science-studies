import java.util.Scanner;

/** Starts the store with its sample data and shows the main menu. */
class Program {

    public static void main(String[] args) {
        new MainMenu(SampleStore.create(), new Scanner(System.in)).show();
    }
}
