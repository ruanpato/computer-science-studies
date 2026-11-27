class Student {
    int enrolmentNumber;
    String name;
    Course[] courses = new Course[4];
    int courseCount = 0;

    public Student(int enrolmentNumber, String name) {
        this.enrolmentNumber = enrolmentNumber;
        this.name = name;
    }

    public void enrol(Course d) {
        this.courses[this.courseCount] = d;
        this.courseCount++;
    }

    public String toString() {
        return "\nName: "
                + this.name
                + "\nEnrolment number: "
                + this.enrolmentNumber
                + "\nCourses: "
                + this.courseCount;
    }

    public void listCourses() {
        for (Course d : this.courses) {
            if (d != null) System.out.println(d);
        }
    }
}
