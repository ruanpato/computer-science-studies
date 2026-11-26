#include <stdio.h>
	int main(void){
		int teste=8,outro=8,cont=1;char barra= '/';
		printf("+/\\");
		while(teste--){
			printf("%c",barra);
			if(barra=='/')barra='\\';
			else if(barra=='\\')barra='/';
		}printf("+\n |");barra=' ';
		while(outro--){
			printf("%c",barra);
			if(outro==0)printf("| \n");
		}printf("+/\\");teste=8;barra='/';
		while(teste--){
			printf("%c",barra);
			if(barra=='/')barra='\\';
			else if(barra=='\\')barra='/';	
		}printf("+\n+/");teste=9;barra='\\';
		while(teste--){
			printf("%c",barra);
			if(barra=='/')barra='\\';
			else if(barra=='\\')barra='/';	
		}
		printf("+\n |");barra=' ';outro=8;cont=0;
		while(outro--){
			printf("%c",barra);
			if(outro==0){
				printf("| \n");cont++;
				if(cont!=5){
					printf(" |");outro=8;
				}
			}
		}printf("+/");teste=9;barra='\\';
		while(teste--){
			printf("%c",barra);
			if(barra=='/')barra='\\';
			else if(barra=='\\')barra='/';	
		}printf("+\n");
		return 0;
	} 