/** Someone who works at the store. Each employee gets the next id of a counter that all share. */
class Employee implements Printable {
    public static int employeeIdSequence = 0;
    public int employeeId;
    public String employeeName;
    public String employeeRole;
    public String employeePhone;
    public String employeeCpf;
    public Money employeeSalary;
    public String hiringDate;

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
}
