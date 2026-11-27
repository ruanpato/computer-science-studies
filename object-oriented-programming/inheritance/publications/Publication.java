import java.util.*;
import java.text.*;

class Publication{
	private String nome;
	private double precoExemplar;
	protected double valorAnuidade;
	private int codEditora;

	Scanner in = new Scanner(System.in);

	public Publication(String nome, double precoExemplar, int codEditora){
		setNome(nome);
		setPrecoExemplar(precoExemplar);
		setCodEditora(codEditora);
	}

	public void calcularAnuidade(){
		setValorAnuidade( (getPrecoExemplar()*12 ));
	}

	public void imprimirDados(){
		DecimalFormat df = new DecimalFormat("0.##");
		String dx;
		dx = df.format(getPrecoExemplar());
		System.out.print("|   Código da editora: " + getCodEditora() + "|\n|   Nome: " + getNome() + "|\n|   Preço do exemplar: R$ " + dx);
		dx = df.format(getValorAnuidade());
		System.out.print("|\n|   Valor anuidade: R$ " + dx + "|\n");
	}

	public void setNome(String nome){
		this.nome = nome;
	}

	public void setPrecoExemplar(double precoExemplar){
		this.precoExemplar = precoExemplar;
	}

	public void setValorAnuidade(double valorAnuidade){
		this.valorAnuidade = valorAnuidade;
	}

	public void setCodEditora(double valorAnuidade){
		this.valorAnuidade = valorAnuidade;
	}

	public String getNome(){
		return this.nome;
	}

	public double getPrecoExemplar(){
		return this.precoExemplar;
	}

	public double getValorAnuidade(){
		return this.valorAnuidade;
	}

	public int getCodEditora(){
		return this.codEditora;
	}

}