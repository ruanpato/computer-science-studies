public class Bebida{
		String nomeBebida;
		double teorAlcoolico;
		double qtdMl;
		double precoVenda;
		int qtdEstoque;

		public Bebida(String nomeBebida, double teorAlcoolico,
			double qtdMl, double precoVenda, int qtdEstoque){
			this.nomeBebida = nomeBebida;
			this.teorAlcoolico = teorAlcoolico;
			this.qtdMl = qtdMl;
			this.precoVenda = precoVenda;
			this.qtdEstoque = qtdEstoque;
		}

		public void comprar(){
			
		}

		public void vender(){
			
		}

		public boolean confereEstoque(int qtdsolicitada){
			if(this.qtdEstoque>qtdsolicitada && this.qtdEstoque>0){
				this.qtdEstoque-=qtdsolicitada;
			}
		}
}