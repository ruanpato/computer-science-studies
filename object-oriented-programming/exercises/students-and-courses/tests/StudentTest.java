import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class StudentTest {

    @Test
    void enrollingAddsTheCourseAfterTheOnesTheStudentHas() {
        Student student = new Student(2000000001, "Pebledona");
        Course first = new Course(11, "Algoritmos e Programação", 4, true);
        Course second = new Course(13, "Programação I", 4, false);

        student.enrol(first);
        student.enrol(second);

        assertEquals(2, student.courseCount);
        assertSame(first, student.courses[0]);
        assertSame(second, student.courses[1]);
        assertEquals(
                "\nName: Pebledona\nEnrolment number: 2000000001\nCourses: 2", student.toString());
    }

    @Test
    void closingACourseMarksItCompleted() {
        Course course = new Course(13, "Programação I", 4, false);
        assertTrue(course.toString().endsWith("\nIn progress"));

        course.close();

        assertTrue(course.completed);
        assertEquals(
                "\nCourse: Programação I\nCode: 13\nCredits: 4\nCourse completed",
                course.toString());
    }
}
