import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;

import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;

import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;

class PayrollTest {
    private final InputStream standardInput = System.in;

    @AfterEach
    void restoreStandardInput() {
        System.setIn(standardInput);
    }

    private static void typing(String lines) {
        System.setIn(new ByteArrayInputStream(lines.getBytes(StandardCharsets.UTF_8)));
    }

    /** An employee whose salary and benefits are fixed, to follow the polymorphic call. */
    private static final class FixedEmployee extends Employee {
        @Override
        public double defineSalary() {
            return 1000;
        }

        @Override
        public double defineBenefits(double total) {
            return total + 1;
        }
    }

    @Test
    void thePayrollAddsTheBenefitsOfTheKindOfEmployeeToTheSalary() {
        assertEquals(1001, new Payroll().calculatePayroll(new FixedEmployee()));
    }

    @Test
    void eachKindOfEmployeeComputesItsBenefits() {
        typing("10\n");
        assertEquals(1100, new Programmer().defineBenefits(1000));
        typing("500\n");
        assertEquals(1050, new Analyst().defineBenefits(1000));
        typing("200\n");
        assertEquals(1200, new Manager().defineBenefits(1000));
    }

    @Test
    void theCompanyKeepsTheEmployeesInTheOrderTheyAreRegistered() {
        Company company = new Company();
        Employee programmer = new Programmer();
        Employee manager = new Manager();

        company.register(programmer);
        company.register(manager);

        assertEquals(2, company.n);
        assertSame(programmer, company.emps[0]);
        assertSame(manager, company.emps[1]);
    }
}
