class Course {
    int code;
    String name;
    int credits;
    boolean completed = false;

    public Course() {}

    public Course(int code, String name, int credits, boolean completed) {
        this.code = code;
        this.name = name;
        this.credits = credits;
        this.completed = completed;
    }

    public String toString() {
        return "\nCourse: "
                + this.name
                + "\nCode: "
                + this.code
                + "\nCredits: "
                + this.credits
                + (this.completed ? "\nCourse completed" : "\nIn progress");
    }

    public void close() {
        this.completed = true;
    }
}
