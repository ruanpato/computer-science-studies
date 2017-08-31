#include <stdio.h>
#include <stdlib.h>



int main(void) {
  int size, i;
  int * v;
  printf("Tamanho: ");
  scanf("%d", &size);
  v = (int*)malloc(sizeof(int) * size);
  for (i = 0; i < size; i++) {
    printf("Conteudo para o indice %d: ", i);
    scanf("%d", &v[i]);
  }
  for (i = 0; i < size; i++) {
    printf("v[%d] = %d\n", i, v[i]);
  }

  free(v);
  return 0;
}