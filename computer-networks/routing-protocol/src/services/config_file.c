#include "../headers/config_file.h"
#include <errno.h>
#include <stdio.h>
#include <string.h>

int read_config_file(const char *file_path, const char *(*read_line)(const char *line, void *target),
                     void *target) {
    FILE *file = fopen(file_path, "r");
    if (file == NULL) {
        fprintf(stderr, "Can't open %s: %s\n", file_path, strerror(errno));
        return 0;
    }
    char line[MAX_CONFIG_LINE];
    int line_number = 0;
    const char *problem = NULL;
    while (problem == NULL && fgets(line, sizeof line, file) != NULL) {
        line_number++;
        if (strchr(line, '\n') == NULL && !feof(file)) {
            problem = "the line is too long";
            break;
        }
        line[strcspn(line, "#\r\n")] = '\0';
        if (line[strspn(line, " \t")] != '\0')
            problem = read_line(line, target);
    }
    fclose(file);
    if (problem != NULL)
        fprintf(stderr, "%s:%d: %s\n", file_path, line_number, problem);
    return problem == NULL;
}
