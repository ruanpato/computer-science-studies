public class Empresa{
	String nomeEmpresa;
	String empresaCNPJ;
	static int numeroFuncionario=0;
	Funcionario[] bodegueiros = new Funcionario[100];

	public Empresa(String nomeEmpresa, String empresaCNPJ){
		this.nomeEmpresa = nomeEmpresa;
		this.empresaCNPJ = empresaCNPJ;
	}

	public void contrata(Funcionario funcionario){
		bodegueiros[numeroFuncionario++] = funcionario;
	}
	
	public void mostra(){
		int i;
		for (i=0; i < numeroFuncionario; i++) {
			System.out.println(bodegueiros[i]);
		}
	}
}