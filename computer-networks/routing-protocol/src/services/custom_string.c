#include "../headers/custom_string.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void print_test(char content[]) {
    printf("%s%s%s%s%s\n", ANSI_BACKGROUND_WHITE, ANSI_FOREGROUND_RED, ANSI_EFFECT_UNDERLINE, content,
           ANSI_EFFECT_RESET);
}

void *allocate_more(void *memory, size_t size) {
    void *larger = realloc(memory, size);
    if (larger == NULL) {
        perror("realloc()");
        exit(1);
    }
    return larger;
}

char *copy_string(const char *content) {
    size_t size = strlen(content) + 1;
    return memcpy(allocate_more(NULL, size), content, size);
}

void write_json_string(FILE *output, const char *content) {
    putc('"', output);
    for (const char *c = content; *c != '\0'; c++) {
        if (*c == '"' || *c == '\\')
            fprintf(output, "\\%c", *c);
        else if (*c == '\n')
            fputs("\\n", output);
        else if ((unsigned char)*c < 0x20)
            fprintf(output, "\\u%04x", (unsigned)(unsigned char)*c);
        else
            putc(*c, output);
    }
    putc('"', output);
}
