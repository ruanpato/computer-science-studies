#ifndef CONFIG_FILE_H
#define CONFIG_FILE_H

// The longest line of a configuration file
#define MAX_CONFIG_LINE 200

// Reads a configuration file and calls read_line for each line that has something besides a comment.
// read_line returns NULL if the line is right, or what is wrong with it.
// Returns 1 if it succeeds, otherwise 0, after printing "file:line: problem" to the standard error.
int read_config_file(const char *file_path, const char *(*read_line)(const char *line, void *target),
                     void *target);

#endif
