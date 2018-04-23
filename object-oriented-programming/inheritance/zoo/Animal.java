class Animal{
	private String nome;
	private int comprimento;
	private String cor;
	private String ambiente;
	private double velocidade;
	private int patas;	

	public Animal(String nome, String cor, String ambiente, int comprimento, double velocidade, int patas){
		setNome(nome);
		setCor(cor);
		setAmbiente(ambiente);
		setComprimento(comprimento);
		setVelocidade(velocidade);
		setPatas(patas);
	}

	public void setNome(String nome){
		this.nome = nome;
	}

	public void setCor(String cor){
		this.cor = cor;
	}

	public void setAmbiente(String ambiente){
		this.ambiente = ambiente;
	}

	public void setComprimento(int comprimento){
		this.comprimento = comprimento;
	}

	public void setVelocidade(double velocidade){
		this.velocidade = velocidade;
	}

	public void setPatas(int patas){
		this.patas = patas;
	}

	public String getNome(){
		return this.nome;
	}

	public int getComprimento(){
		return this.comprimento;
	}
	
	public int getPatas(){
		return this.patas;
	}

	public String getCor(){
		return this.cor;
	}

	public String getAmbiente(){
		return this.ambiente;
	}

	public double getVelocidade(){
		return this.velocidade;
	}

	public void dados(){
		System.out.println("Animal: " + getNome() + "\nComprimento: " + getComprimento() + " cm\nPatas: " + getPatas() + "\nCor: " + getCor() + "\nAmbiente: " + getAmbiente() + "\nVelocidade: " + getVelocidade() + " m/s");
	}
}