import java.util.Scanner;

public class Payroll {

    public double calculatePayroll(Employee emp) {
        double total = 0.0;
        total = emp.defineSalary();
        total = emp.defineBenefits(total); // polymorphic call
        return total;
    }

    public static void main(String[] args) {
        Payroll payroll = new Payroll();
        Company company = new Company();
        Employee emp = null;
        while (true) {
            System.out.println("1 - Programmer");
            System.out.println("2 - Analyst");
            System.out.println("3 - Manager");
            System.out.println("4 - Exit");
            System.out.println("Choose the option:");
            Scanner scan = new Scanner(System.in);
            int option = scan.nextInt();
            if (option == 4) System.exit(0);
            switch (option) {
                case 1:
                    emp = new Programmer(); // Upcast
                    break;
                case 2:
                    emp = new Analyst(); // Upcast
                    break;
                case 3:
                    emp = new Manager(); // Upcast
                    break;
                default:
                    System.out.println("Invalid option");
                    continue;
            }
            company.register(emp); // Passing an object that was upcast
            System.out.println(
                    "Total salary: "
                            + payroll.calculatePayroll(emp)); // Passing an object that was upcast
        }
    }
}
