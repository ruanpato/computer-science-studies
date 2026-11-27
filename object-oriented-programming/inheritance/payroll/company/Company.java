public class Company {
    Employee[] emps = new Employee[10]; // Array of the superclass type
    int n = 0;

    public void register(Employee emp) { // Takes an argument of the superclass type
        emps[n] = emp;
        n++;
    }
}
