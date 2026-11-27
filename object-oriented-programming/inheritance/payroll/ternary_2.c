#include <stdio.h>
#include <string.h>

int main(){
	char sexo[20];
	fgets(sexo,20,stdin);
	printf(sexo[0] == 'M' ? "Masculino\n" : sexo[0] == 'F' ? "Feminino\n" : "Outro\n");
	return 0;
}