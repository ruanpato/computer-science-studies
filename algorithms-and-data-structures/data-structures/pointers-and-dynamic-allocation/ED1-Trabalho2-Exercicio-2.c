#include <stdio.h>
#include <stdlib.h>

/*2) Altere o programa para armazenar uma estrutura em 
cada posição do vetor.
typedef struct{
  char nome[50];
  char endereco[100];
  int matricula;
}estudante;*/

typedef struct{
  char nome[50];
  char endereco[100];
  int matricula;
}aluno;

int main(void) {
  int size, i;
  aluno * v;
  printf("tamanho: ");
  scanf("%d", &size);
  v = (aluno*)malloc(sizeof(aluno) * size);
  for (i = 0; i < size; i++) {
    printf("conteudo para o indice %d:\n", i);
    printf("Nome: ");
    scanf(" %s", v[i].nome);
    printf("Endereco: ");
    scanf(" %s", v[i].endereco);
    printf("Matricula: ");
    scanf(" %d", &v[i].matricula);
  }
  for (i = 0; i < size; i++) {
    printf("v[%d]:\nNome: %s\nEndereço: %s\nMatricula %d\n", i, v[i].nome, v[i].endereco, v[i].matricula);
  }
  
  free(v);
  return 0;
}