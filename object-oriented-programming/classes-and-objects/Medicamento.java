import java.util.*;

class Medicamento{
	// #### Atributos #### //
	private static int seqCodMedicamento = 0;
	private int codMedicamento;
	private String nomeMedicamento;
	private double precoVendaMedicamento;
	private Data dataValidadeMedicamento;
	private Laboratorio laboratorioMedicamento;
	private boolean receitaObrigatoriaMedicamento;
	private int qtdEstoqueMedicamento;
	// #### Atributos #### //

	Scanner in = new Scanner(System.in);

	// ***** Métodos ***** //
	private Medicamento(String nomeMedicamento, double precoVendaMedicamento, boolean receitaObrigatoriaMedicamento, int qtdEstoqueMedicamento){
		this.codMedicamento = seqCodMedicamento++;
		this.nomeMedicamento = nomeMedicamento;
		this.precoVendaMedicamento = precoVendaMedicamento;
		this.receitaObrigatoriaMedicamento = receitaObrigatoriaMedicamento;
		this.qtdEstoqueMedicamento = qtdEstoqueMedicamento;
		laboratorioMedicamento = new Laboratorio("OldQuimica", "LABORATÓRIO OLD QUÍMICA COM. E IND. LTDA.", "00.000.000/0001-00", "Nº 0000-0.000.000-0", "RUA DE EXEMPLO, 123 - CIDADE - UF", "00) 0000-0000");
		dataValidadeMedicamento = new Data("27", "03", "2019");
	}

	private void reajustarPrecoVendaMedicamento(double percentual){
		this.precoVendaMedicamento += this.precoVendaMedicamento*percentual;
		System.out.println("|   Novo preço do medicamento: R$%2.lf|"+this.precoVendaMedicamento);
	}

	private void venderMedicamento(int quantidade){
		boolean receita;
		if(this.receitaObrigatoriaMedicamento == true){
			System.out.println("|   O medicamento selecionado só pode ser vendido sob receita médica!|\n|   O cliente possui receita médica para o mesmo ?(1 - Sim ou 2 - Não)|");
			receita = in.nextBoolean();
			if(receita == true){
				if(this.qtdEstoqueMedicamento >= quantidade){
					this.qtdEstoqueMedicamento -= quantidade;
					System.out.println("|   Venda efetuada com sucesso!|");
				}else{
					System.out.println("|   Quantidade solicitada superior ao estoque!|\n|   Quantidade em estoque:" + this.qtdEstoqueMedicamento);
				}
			}else{
				System.out.println("|  Venda cancelada!|");
			}
		}else{
			if(this.qtdEstoqueMedicamento >= quantidade){
				this.qtdEstoqueMedicamento -= quantidade;
				System.out.println("|   Venda efetuada com sucesso!|");
			}else{
				System.out.println("|   Quantidade solicitada superior ao estoque!|\n|   Quantidade em estoque:" + this.qtdEstoqueMedicamento);
			}
		}
	}

	private void comprarMedicamento(int quantidade){
		this.qtdEstoqueMedicamento = quantidade;
		System.out.println("|   Estoque abastecido!|");
	}

	private void mostraDadosMedicamento(){
		System.out.printf("|   Medicamento:\n|   Código: %d\n|   Nome: %s\n|   Preço de venda: %lf\n", this.codMedicamento, this.nomeMedicamento, this.precoVendaMedicamento);
		this.laboratorioMedicamento.mostraLaboratorio();
		this.dataValidadeMedicamento.mostraData();
		if(receitaObrigatoriaMedicamento == true)
			System.out.println("|   Receita obrigatória: Sim");
		else
			System.out.println("|   Receita obrigatória: Não");
		System.out.println("|   Quantidade em estoque:" + this.qtdEstoqueMedicamento;);
	}
	// ***** Métodos ***** //

}
