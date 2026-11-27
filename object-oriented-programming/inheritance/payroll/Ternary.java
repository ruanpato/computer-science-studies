import java.util.*;

class Ternary {
    public static void main(String[] args) {
        int average;
        Scanner in = new Scanner(System.in);
        average = in.nextInt();
        System.out.println(average < 4 ? "Failed" : average >= 7 ? "Passed" : "Final");
    }
}
