import java.util.*;

class Empresa{
	public String nomeFantasiaEmpresa;
	public String cnpjEmpresa;
	public String telefoneEmpresa;

	Scanner in = new Scanner(System.in);

	public Empresa(String nomeFantasiaEmpresa, String cnpjEmpresa, String telefoneEmpresa){
		this.nomeFantasiaEmpresa = nomeFantasiaEmpresa;
		this.cnpjEmpresa = cnpjEmpresa;
		this.telefoneEmpresa = telefoneEmpresa;
	}

	public String toString(){
		return "\n|   Nome fantasia: " + this.nomeFantasiaEmpresa + "|\n|   CNPJ: " + this.cnpjEmpresa + "|\n";
	}

	public void mostraEmpresas(ArrayList<Empresa> empresas){
		int i;
		for (i = 0; i < empresas.size(); i++){
			Empresa aux = empresas.get(i);
			String dados = aux.toString();
			System.out.println("\n|   Dados da empresa " + (i+1) + "|" + dados);
		}
	}

	public void mostraEmpresa(String cnpj, ArrayList<Empresa> empresas){//busca por cnpj
		int find = 0, i;
		for (i = 0; i < empresas.size(); i++){
			Empresa aux = empresas.get(i);
			if(aux.cnpjEmpresa.equals(cnpj)){
				String dados = aux.toString();
				System.out.println("\n|   Dados da empresa " + "|" + dados);
				find++;
			}else{

			}
		}
		if(find == 0)
			System.out.println("|   Não existe empresa associada ao CNPJ indicado.|");
	}

}
