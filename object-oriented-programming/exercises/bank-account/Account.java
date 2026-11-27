class Account{
	int numero;
	String dono;
	double saldo;

	public boolean sacar(double valorSaque){
		if (valorSaque<=this.saldo){
			this.saldo-=valorSaque;
			System.out.printf("Saque efetuado com sucesso.\nSaldo restante: R$ %2.f",this.saldo);
			return true;
		}else{
			System.out.println("Saldo insuficiente.");
			return false;
		}
	}

}
