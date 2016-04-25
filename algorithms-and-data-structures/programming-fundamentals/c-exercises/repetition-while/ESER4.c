#include <stdio.h>
	
int main(void){
	int serie=0,alunosT=0,livros=0,livrosQ=0,redaT=0, reda;
	scanf("%d",&serie);livrosQ=livros;
	while(serie!=0){
		scanf("%d %d",&livros,&reda);
		if(serie==3){
			alunosT++;if(reda==0)redaT++;
		}
		if(serie==4&&livros>livrosQ)livrosQ=livros;
	scanf("%d",&serie);
	}printf("Alunos da terceira serie: %d\nA maior quantidade de livros lida por um aluno que esta na quarta serie: %d\nAlunos que nao gostam de fazer redacao e estao na terceira serie aproximadamente: %.0lf%%\n",alunosT,livrosQ,redaT*(((alunosT*100.0)/alunosT)/alunosT));
	return 0;
}
