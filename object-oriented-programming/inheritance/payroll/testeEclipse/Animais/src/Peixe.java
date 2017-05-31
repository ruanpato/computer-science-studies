public class Peixe extends Animal{
	private String caracteristica;

	public Peixe(String nome, String caracteristica, int comprimento, double velocidade){
		super(nome,"cinzenta","mar",comprimento,velocidade,0);
		this.caracteristica = caracteristica;
	}
	
	void alteraCaracteristica(String caracteristica){
		this.caracteristica = caracteristica;
	}

	// retorna a características de um determinado peixe;
	String caracteristica(){
		return this.caracteristica;
	}

	//Imprimir dados
	void dados(){
		System.out.println("Animal: "+this.nome);
		System.out.println("Comprimento: "+this.comprimento+" cm");
		System.out.println("Patas: "+this.patas);
		System.out.println("Cor: "+this.cor);
		System.out.println("Ambiente: "+this.ambiente);
		System.out.println("Velocidade: "+this.velocidade+" m/s");
		System.out.println("Característica: "+this.caracteristica);
	}
}
