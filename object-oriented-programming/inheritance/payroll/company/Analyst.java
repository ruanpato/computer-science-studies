import java.util.Scanner;

public class Analyst extends Employee {

    @Override
    public double defineBenefits(double total) {
        double savings = 0.0;
        Scanner scan = new Scanner(System.in);
        System.out.println("Enter the amount saved in the project: ");
        savings = scan.nextDouble();
        total += (0.10 * savings);
        return total;
    }
}
