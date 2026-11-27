import java.util.Scanner;

public class Manager extends Employee {

    @Override
    public double defineBenefits(double total) {
        double bonus = 0.0;
        Scanner scan = new Scanner(System.in);
        System.out.println("Enter the bonus: ");
        bonus = scan.nextDouble();
        total += bonus;
        return total;
    }
}
