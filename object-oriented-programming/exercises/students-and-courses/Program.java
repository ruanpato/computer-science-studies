class Program{
    public static void main(String[] args){
        Student student = new Student(2000000001, "Pebledona");

        student.enrol(new Course(11, "Algoritmos e Programação", 4, true));
        student.enrol(new Course(13, "Programação I", 4, false));
        student.enrol(new Course(14, "Programação II", 4, false));
        
        student.courses[1].close();
        System.out.println(student);
        student.listCourses();
    }
}