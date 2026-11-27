import java.util.Scanner;

public class Programmer extends Employee {

    @Override
    public double defineBenefits(double total) {
        double productivity = 0.0;
        Scanner scan = new Scanner(System.in);
        System.out.println("Enter the productivity percentage");
        productivity = scan.nextDouble();
        total += (total * productivity) / 100;
        return total;
    }
}
