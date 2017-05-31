public class Animal{
	protected String nome;
	protected int comprimento;
	protected int patas;
	protected String cor;
	protected String ambiente;
	protected double velocidade;

	//Construtor
	public Animal(String nome, String cor, String ambiente, int comprimento, double velocidade, int patas){
		this.nome = nome;
		this.cor = cor;
		this.ambiente = ambiente;
		this.comprimento = comprimento;
		this.velocidade = velocidade;
		this.patas = 4;
	}

	void alteraNome(String nome){
		this.nome = nome;
	}
	
	void alteraComprimento(int comprimento){
		this.comprimento = comprimento;
	}
	
	void alteraPatas(int patas){
		this.patas = patas;
	}

	void alteraCor(String cor){
		this.cor = cor;
	}
	
	void alteraAmbiente(String ambiente){
		this.ambiente = ambiente;
	}

	void alteraVelocidade(double velocidade){
		this.velocidade = velocidade;
	}
	
	void dados(){
		System.out.println("Animal: "+this.nome);
		System.out.println("Comprimento: "+this.comprimento+" cm");
		System.out.println("Patas: "+this.patas);
		System.out.println("Cor: "+this.cor);
		System.out.println("Ambiente: "+this.ambiente);
		System.out.println("Velocidade: "+this.velocidade+" m/s");
	}

}