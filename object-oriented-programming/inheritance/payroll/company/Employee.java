import java.util.Scanner;

public abstract class Employee {

    public double defineSalary() {
        double salary = 0.0;
        Scanner scan = new Scanner(System.in);
        System.out.println("Enter the salary");
        salary = scan.nextDouble();
        return salary;
    }

    public abstract double defineBenefits(double total);
}
