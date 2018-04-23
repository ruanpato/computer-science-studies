class Peixe extends Animal{
	private String caracteristica;

	public Peixe(String nome, String caracteristica, int comprimento, double velocidade){
		super(nome, "Cinzenta", "Mar", comprimento, velocidade, 0);
		setCaracteristica(caracteristica);
	}

	public void setCaracteristica(String caracteristica){
		this.caracteristica = caracteristica;
	}

	public String getCaracteristica(){ // retorna as características de um determinado peixe;
		return this.caracteristica;
	}

	@Override
	public void dados(){ // imprimir na tela todos os dados
		System.out.println("Animal: " + getNome() + "\nComprimento: " + getComprimento() + " cm\nPatas: " + getPatas() + "\nCor: " + getCor() + "\nAmbiente: " + getAmbiente() + "\nVelocidade: " + getVelocidade() + " m/s");
	}
}