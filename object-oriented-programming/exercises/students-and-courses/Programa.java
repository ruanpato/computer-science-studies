class Programa{
    public static void main(String[] args){
        Aluno aa = new Aluno(2000000001, "Pebledona");

        aa.matricular(new Disciplina(11, "Algoritmos e Programação", 4, true));
        aa.matricular(new Disciplina(13, "Programação I", 4, false));
        aa.matricular(new Disciplina(14, "Programação II", 4, false));
        
        aa.disciplinas[1].encerrar();
        System.out.println(aa);
        aa.listarDisciplinas();
    }
}