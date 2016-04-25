#include <stdio.h>
#define pessoas 200
int main(void){
	int id=0,idade=0,notapeca=0,cont10=0,i=0,mediaIdade=0,contmoi5=0,idadeanterior=0,IDanterior=0;char porcento='%';
	for (i = 0; i < pessoas; ++i){
		scanf("%d %d %d",&idade,&id,&notapeca);
		if(notapeca==10)cont10++;
		mediaIdade+=idade;
		if(notapeca<=5)contmoi5++;
		if(idade>idadeanterior){idadeanterior=idade;IDanterior=id;}
	}printf("Notas 10 foram: %d\nA Media de idade do publico aproximadamente: %d\nNotas 5 ou menor: %d%c\nID da pessoa mais velha: %d\n",
	cont10,mediaIdade/pessoas,contmoi5*(((pessoas*100)/pessoas)/pessoas),porcento,IDanterior);
	return 0;
}
