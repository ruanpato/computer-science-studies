class Student{
    int matricula;
    String nome;
    Course[] disciplinas = new Course[4];
    int qtdD = 0;  

    public Student(int matricula, String nome){
		this.matricula = matricula;
		this.nome = nome;
    }
 
    public void matricular(Course d){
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
        for(Course d : this.disciplinas){
            if(d != null)
                System.out.println(d);
        }
    }
    
}