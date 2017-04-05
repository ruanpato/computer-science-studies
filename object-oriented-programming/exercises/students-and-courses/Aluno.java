class Aluno{
    int matricula;
    String nome;
    Disciplina[] disciplinas = new Disciplina[4];
    int qtdD = 0;  

    public Aluno(int matricula, String nome){
		this.matricula = matricula;
		this.nome = nome;
    }
 
    public void matricular(Disciplina d){
        this.disciplinas[this.qtdD] = d;
        this.qtdD++;
    }
 
    public String toString(){
        return
            "\nNome: " + this.nome +
            "\nMatrícula: " + this.matricula +
            "\nDisciplinas: " + this.qtdD;
    }
 
    public void listarDisciplinas(){
        for(Disciplina d : this.disciplinas){
            if(d != null)
                System.out.println(d);
        }
    }
    
}