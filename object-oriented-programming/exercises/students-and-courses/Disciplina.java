class Disciplina{
    int codigo;
    String nome;
    int creditos;
    boolean concluida = false;
 
    public Disciplina(){}
 
    public Disciplina(int codigo, String nome, int creditos, boolean concluida)
    {
        this.codigo = codigo;
        this.nome = nome;
        this.creditos = creditos;
        this.concluida = concluida;
    }
 
    public String toString()
    {
        return
            "\nDisciplina: " + this.nome +
            "\nCódigo: " + this.codigo +
            "\nCréditos: " + this.creditos +
            (this.concluida ? "\nDisciplina concluída" : "\nEm andamento");
    }
 
    public void encerrar()
    {
        this.concluida = true;
    }
}