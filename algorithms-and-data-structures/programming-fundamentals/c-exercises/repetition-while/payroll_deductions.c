#include <stdio.h>
int main(void){
	int Codigo,dependentes,horas,funcionario; double SalarioBruto;
	for (funcionario = 0; funcionario < 10; funcionario++){
		scanf("%d %d %d",&Codigo,&horas,&dependentes);SalarioBruto=12*horas+40*dependentes;
		printf("Codigo: %d:\n|INSS: R$%.2lf|\n|IR: R$%.2lf|\n|Salario liquido: R$%.2lf|\n",Codigo,SalarioBruto*0.085,SalarioBruto*0.05,SalarioBruto-(SalarioBruto*0.085)-(SalarioBruto*0.05));
	}
	return 0;
}
