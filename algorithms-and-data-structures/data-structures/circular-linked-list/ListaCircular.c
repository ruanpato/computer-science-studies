#include <stdio.h>
#include <stdlib.h>
/*Struct---------------------------------------------------------------------------------------------------------------------------------------------------*/

typedef struct EL{
	int Informacion;
	struct EL * Cerca;
} List; 

/*Inicializar----------------------------------------------------------------------------------------------------------------------------------------------*/

List * Incializacion(){
	return NULL;
}

/*Insercion--------------------------------------------------------------------------------------------------------------------------------------------*/

List * Insercion(List * XR, int Informacion){
	List * n = (List*)malloc(sizeof(List));
	List * r, * p, * a, * b;
	int aux;

	n->Informacion = Informacion;

	if(XR == NULL){
		XR = n;
		n->Cerca = n;
		return XR;
	}

	if(XR->Cerca == XR){
		XR->Cerca = n;
		n->Cerca = XR;
		if(XR->Informacion < n->Informacion){
			aux = XR->Informacion;
			XR->Informacion = n->Informacion;
			n->Informacion = aux;
		}
		return XR;
	}

	r = p = XR;
	r = r->Cerca;
	for(;r != XR; r = r->Cerca){
		p = r;
	}

	p->Cerca = n;
	n->Cerca = r;

	a = b = XR;
	a = a->Cerca;
	for(;a != XR; a = a->Cerca){
		if(a->Informacion > b->Informacion){
			aux = a->Informacion;
			a->Informacion = b->Informacion;
			b->Informacion = aux;
		}
		b = a;
	}

	return XR;
}

/*Borrar------------------------------------------------------------------------------------------------------------------------------------------------*/

List * Borrar(List * XR, int Informacion){
	List * p, * r;
	p = r = XR;
	if(XR->Cerca == XR){
		if(XR->Informacion == Informacion){
			free(XR);
			XR = NULL;
		}
		return XR;
	}

	r = r->Cerca;
	for(;r != XR; r = r->Cerca){
		if(r->Informacion == Informacion){
			p->Cerca = r->Cerca;
			free(r);
			r = NULL;
			return XR;
		}
		p = r;
	}
	return XR;
}

/*Impresion-----------------------------------------------------------------------------------------------------------------------------------------------*/

void Impression(List *XR){
	List *p = XR;
	
	if(p != NULL){
		do{
			printf("%d\n", p->Informacion);
			p = p->Cerca;
		}while(p != XR);
	}else{
		printf("\nA List esta vazia\n");
	}
}

/*Main-----------------------------------------------------------------------------------------------------------------------------------------------------*/

int main(){
	List * XR = Incializacion();
	XR = Insercion(XR,2);
	XR = Insercion(XR,1);
	XR = Insercion(XR,13);
	XR = Insercion(XR,37);
	XR = Insercion(XR,559);
	XR = Insercion(XR,5591);
	XR = Insercion(XR,1123);
	Impression(XR);
	Borrar(XR,5);
	Borrar(XR,5591);
	printf("\n/===========================================================================================================================================================/\n\n");
	Impression(XR);
	return 0;
}

/*FIM==========================================================================================================================================================*/