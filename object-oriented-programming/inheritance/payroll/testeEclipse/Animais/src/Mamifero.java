public class Mamifero extends Animal{
	private String alimento;

	public Mamifero(String nome, String cor, String alimento, int comprimento, double velocidade, int patas){
		super(nome,cor,"Terra",comprimento,velocidade,0);
		this.alimento = alimento;
	}

	void alteraAlimento(String alimento){
		this.alimento = alimento;
	}

	// retorna o alimento de um determindado uso
	String alimento(){
		return this.alimento;
	}

	// imprimir na tela todos os dados
	void dados(){
		System.out.println("Animal: "+this.nome);
		System.out.println("Comprimento: "+this.comprimento+" cm");
		System.out.println("Patas: "+this.patas);
		System.out.println("Cor: "+this.cor);
		System.out.println("Ambiente: "+this.ambiente);
		System.out.println("Velocidade: "+this.velocidade+" m/s");
		System.out.println("Alimento: "+this.alimento);
	} 

}