class Mammal extends Animal{
	private String alimento;

	public Mammal(String nome, String cor, String alimento,int comprimento, double velocidade, int patas){
		super(nome, cor, "Terra", comprimento, velocidade, patas);
		setAlimento(alimento);
	}

	public void setAlimento(String alimento){
		this.alimento = alimento;
	}

	public String getAlimento(){
		return this.alimento;
	}

	@Override
	public void dados(){
		System.out.println("Animal: " + getNome() + "\nComprimento: " + getComprimento() + " cm\nPatas: " + getPatas() + "\nCor: " + getCor() + "\nAmbiente: " + getAmbiente() + "\nVelocidade: " + getVelocidade() + " m/s\nAlimento: " + getAlimento());
	}

}