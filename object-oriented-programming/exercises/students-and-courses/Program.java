class Program{
    public static void main(String[] args){
        Student aa = new Student(2000000001, "Pebledona");

        aa.matricular(new Course(11, "Algoritmos e Programação", 4, true));
        aa.matricular(new Course(13, "Programação I", 4, false));
        aa.matricular(new Course(14, "Programação II", 4, false));
        
        aa.disciplinas[1].encerrar();
        System.out.println(aa);
        aa.listarDisciplinas();
    }
}