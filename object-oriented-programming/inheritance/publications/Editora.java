import java.util.*;

class Editora{
	private int codEditora;
	private String nome;
	private String cnpj;

	Scanner in = new Scanner(System.in);

	public Editora(int codEditora, String nome, String cnpj){
		setCodEditora(codEditora);
		setNome(nome);
		setCNPJ(cnpj);
	}

	public void setCodEditora(int codEditora){
		this.codEditora = codEditora;
	}

	public void setNome(String nome){
		this.nome = nome;
	}

	public void setCNPJ(String cnpj){
		this.cnpj = cnpj;
	}

	public int getCodEditora(){
		return this.codEditora;
	}

	public String getNome(){
		return this.nome;
	}

	public String getCNPJ(){
		return this.cnpj;
	}
	
}