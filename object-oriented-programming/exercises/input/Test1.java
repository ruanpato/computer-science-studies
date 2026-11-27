import java.util.Scanner;

public class Test1 {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);
        int count = scanner.nextInt();
        while (count > 0) {
            int id = count;
            int number = scanner.nextInt();
            System.out.println("Number " + (count - id) + ": Equals: " + number);
            count--;
        }
    }
}
