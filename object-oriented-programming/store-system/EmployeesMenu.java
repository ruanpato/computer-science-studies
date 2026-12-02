import java.util.List;
import java.util.Scanner;

/** The menu of the employees: hire and list. */
class EmployeesMenu {
    private final List<Employee> employees;
    private final Scanner in;

    public EmployeesMenu(Store store, Scanner in) {
        this.employees = store.employees();
        this.in = in;
    }

    public void show() {
        int option;
        do {
            System.out.print(
                    "\n\n"
                            + Line.title("Employees menu")
                            + "\n|   1) Register an employee.|\n|   2) See every employee.|\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
            option = Input.nextInt(in);
            switch (option) {
                case 1:
                    hireEmployee();
                    break;
                case 2:
                    showEmployees();
                    break;
                case 0:
                    break;
                case 1938:
                    MainMenu.exit();
                    break;
                default:
                    System.out.println("\n\n" + Line.problem("Invalid option") + "\n\n");
            }
        } while (option != 0);
    }

    /** Reads a new employee and adds them, unless a value typed breaks a rule of the class. */
    public void hireEmployee() {
        try {
            employees.add(readEmployee());
        } catch (InvalidValueException e) {
            System.out.print(
                    "|\n" + Line.problem("Employee not hired. " + e.getMessage()) + "\n\n");
        }
    }

    private Employee readEmployee() {
        System.out.print("\n|   Enter the data of the new employee:|\n|   Name: ");
        String name = Input.lineAfterNumber(in);
        System.out.print("|\n|   Role: ");
        String role = in.nextLine();
        System.out.print("|\n|   Phone: ");
        String phone = in.nextLine();
        System.out.print("|\n|   CPF: ");
        String cpf = in.nextLine();
        System.out.print("|\n|   Salary: ");
        Money salary = Input.nextMoney(in);
        System.out.println("|\n|   Hiring date: ");
        String hiringDate = Input.lineAfterNumber(in);
        System.out.println("|");
        return new Employee(name, role, phone, cpf, salary, hiringDate);
    }

    public void showEmployees() {
        for (int i = 0; i < employees.size(); i++) {
            System.out.println("\n|   Data of employee " + (i + 1) + "|" + employees.get(i));
        }
    }
}
