import java.util.*;

class Company{
	public String nomeFantasiaEmpresa;
	public String cnpjEmpresa;
	public String telefoneEmpresa;

	Scanner in = new Scanner(System.in);

	public Company(String nomeFantasiaEmpresa, String cnpjEmpresa, String telefoneEmpresa){
		this.nomeFantasiaEmpresa = nomeFantasiaEmpresa;
		this.cnpjEmpresa = cnpjEmpresa;
		this.telefoneEmpresa = telefoneEmpresa;
	}

	public String toString(){
		return "\n|   Nome fantasia: " + this.nomeFantasiaEmpresa + "|\n|   CNPJ: " + this.cnpjEmpresa + "|\n";
	}

	public void mostraEmpresas(ArrayList<Company> empresas){
		int i;
		for (i = 0; i < empresas.size(); i++){
			Company aux = empresas.get(i);
			String dados = aux.toString();
			System.out.println("\n|   Dados da empresa " + (i+1) + "|" + dados);
		}
	}

	public void mostraEmpresa(String cnpj, ArrayList<Company> empresas){//busca por cnpj
		int find = 0, i;
		for (i = 0; i < empresas.size(); i++){
			Company aux = empresas.get(i);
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
