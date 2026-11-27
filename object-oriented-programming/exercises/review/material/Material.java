public class Material{
	private int codigo;
	private String nome;
	private int qtdEstoque;

	public void exibeDadosMaterial(){
		System.out.println("Código: "+this.codigo+"\nNome: "+this.nome+"\nQuantidade em estoque: "+this.qtdEstoque);
	}

	public Material(String auxNome, int auxCodigo){
		this.nome = auxNome;
		this.codigo = auxCodigo;
		this.qtdEstoque = 0;
	}

	public Material(int auxCodigo, String auxNome, int auxQtdEstoque){
		this.codigo = auxCodigo;
		this.nome = auxNome;
		this.qtdEstoque = auxQtdEstoque;
	}

	public void setQtdEstoque(int auxQtdEstoque){
		this.qtdEstoque = auxQtdEstoque;
	}

	public void setNome(String auxNome){
		this.nome = auxNome;
	}

	public void retirar(int qtdRetirada){
		if(qtdRetirada>0){			
			if(this.qtdEstoque>=qtdRetirada){
				this.qtdEstoque -= qtdRetirada;
				System.out.println("Retirado com sucesso");
			}else{
				System.out.println("Quantidade em estoque insuficiente!!");
				System.out.println("Quantidade disponível em estoque: "+this.qtdEstoque);
			}
		}else{
			System.out.println("Valor solicitado de retirada invalido!!!");
		}
	}

	public void abastecer(int qtdAbastecimento){
		this.qtdEstoque += qtdAbastecimento;
		System.out.println("Quantidade atual em estoque: "+this.qtdEstoque);
	}

}