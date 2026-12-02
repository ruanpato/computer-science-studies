import java.util.*;

class Employee implements Printable {
    public static int employeeIdSequence = 0;
    public int employeeId;
    public String employeeName;
    public String employeeRole;
    public String employeePhone;
    public String employeeCpf;
    public Money employeeSalary;
    public String hiringDate;

    Scanner in = new Scanner(System.in);

    public Employee(
            String employeeName,
            String employeeRole,
            String employeePhone,
            String employeeCpf,
            Money employeeSalary,
            String hiringDate) {
        this.employeeName = Require.name("name of an employee", employeeName);
        this.employeeRole = employeeRole;
        this.employeePhone = employeePhone;
        this.employeeCpf = employeeCpf;
        this.employeeSalary = Require.price("salary", employeeSalary);
        this.hiringDate = hiringDate;
        this.employeeId = Employee.employeeIdSequence++;
    }

    @Override
    public String kind() {
        return "Employee";
    }

    @Override
    public String name() {
        return employeeName;
    }

    @Override
    public String summary() {
        return employeeRole + ", id " + employeeId;
    }

    public String toString() {
        return "\n|   ID: "
                + this.employeeId
                + "|\n|   Name: "
                + this.employeeName
                + "|\n|   Role: "
                + this.employeeRole
                + "|\n|   Phone: "
                + this.employeePhone
                + "|\n|   CPF: "
                + this.employeeCpf
                + "|\n|   Salary: "
                + this.employeeSalary.decimal()
                + "|\n|   Hiring date: "
                + this.hiringDate
                + "|\n";
    }

    public void showEmployees(ArrayList<Employee> bodegaKeepers) {
        int i;
        for (i = 0; i < bodegaKeepers.size(); i++) {
            Employee aux = bodegaKeepers.get(i);
            String data = aux.toString();
            System.out.println("\n|   Data of employee " + (i + 1) + "|" + data);
        }
    }

    public void employeesMenu(ArrayList<Employee> employees) {
        int option;
        do {
            System.out.print(
                    "\n\n|   Employees menu|\n|   1) Register an employee.|\n|   2) See every employee.|\n|   0) Back to the main menu.|\n|   1938) Close Program|\n\n\n");
            option = Input.nextInt(in);
            switch (option) {
                case 1:
                    try {
                        employees.add(hireEmployee(employees));
                    } catch (InvalidValueException e) {
                        System.out.print("|\n|   Employee not hired. " + e.getMessage() + "|\n\n");
                    }
                    break;
                case 2:
                    showEmployees(employees);
                    break;
                case 0:
                    break;
                case 1938:
                    System.out.println("\n\n|   Exiting...|\n\n");
                    System.exit(0);
                    break;
                default:
                    System.out.println("\n\n|   Invalid option|\n\n");
            }
        } while (option != 0);
    }

    public Employee hireEmployee(ArrayList<Employee> bodegaKeepers) {
        String employeeName, employeeRole, employeePhone, employeeCpf, hiringDate;
        Money employeeSalary;
        System.out.print("\n|   Enter the data of the new employee:|\n|   Name: ");
        employeeName = in.nextLine();
        employeeName = in.nextLine();
        System.out.print("|\n|   Role: ");
        employeeRole = in.nextLine();
        System.out.print("|\n|   Phone: ");
        employeePhone = in.nextLine();
        System.out.print("|\n|   CPF: ");
        employeeCpf = in.nextLine();
        System.out.print("|\n|   Salary: ");
        employeeSalary = Input.nextMoney(in);
        System.out.println("|\n|   Hiring date: ");
        hiringDate = in.nextLine();
        hiringDate = in.nextLine();
        System.out.println("|");
        return (new Employee(
                employeeName,
                employeeRole,
                employeePhone,
                employeeCpf,
                employeeSalary,
                hiringDate));
    }
}
