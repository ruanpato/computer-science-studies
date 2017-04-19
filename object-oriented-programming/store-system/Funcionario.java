	public class Funcionario{
	String nomeFuncionario;
	String enderecoFuncionario;
	String emailFuncionario;
	static int cont;
	int a;
	
	public Funcionario(String nomeFuncionario, String enderecoFuncionario,
		String emailFuncionario){
		this.nomeFuncionario = nomeFuncionario;
		this.enderecoFuncionario = enderecoFuncionario;
		this.emailFuncionario = emailFuncionario;
		this.cont = cont;
		cont++;
		a = cont;
	}


	public String toString(){
		return "Código do funcionário"+this.cont+"\nNome: "+this.nomeFuncionario
		+"\nEndereço: "+this.enderecoFuncionario+"\nEmail: "
		+this.emailFuncionario+"\n--------------------------------------------------------------------";
	}
}