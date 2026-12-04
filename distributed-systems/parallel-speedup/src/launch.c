#include "launch.h"

#include <errno.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static char program[4096] = "./speedup-mpi";

void set_program_path(const char *argv0) {
    const char *slash = strrchr(argv0, '/');
    int folder = slash == NULL ? 0 : (int)(slash - argv0) + 1;
    snprintf(program, sizeof program, "%.*s%s", folder, argv0, "speedup-mpi");
}

/* In the child: the arguments of mpirun, then the program. Does not return. */
static void start(int processes, const char *const *arguments, int output) {
    /* More processes than processors are allowed, and none is tied to a processor, because other programs may
       have been tied to the same one. */
    char count[16];
    snprintf(count, sizeof count, "%d", processes);
    const char *line[32] = {"mpirun", "--oversubscribe", "--bind-to", "none", "-n", count, program};
    size_t length = 7;
    while (*arguments != NULL && length < sizeof line / sizeof *line - 1) {
        line[length++] = *arguments++;
    }
    line[length] = NULL;
    dup2(output, STDOUT_FILENO);
    /* Nothing of it may read the input of this program. */
    if (freopen("/dev/null", "r", stdin) == NULL) {
        _exit(127);
    }
    execvp(line[0], (char *const *)line);
    fprintf(stderr, "speedup: mpirun does not start: %s. Install Open MPI, or use the container.\n",
            strerror(errno));
    _exit(127);
}

bool run_mpi(int processes, const char *const *arguments, mpi_result *r) {
    int ends[2];
    fflush(NULL);
    if (pipe(ends) != 0) {
        perror("speedup: pipe");
        return false;
    }
    pid_t child = fork();
    if (child == -1) {
        perror("speedup: fork");
        close(ends[0]);
        close(ends[1]);
        return false;
    }
    if (child == 0) {
        close(ends[0]);
        start(processes, arguments, ends[1]);
    }
    close(ends[1]);
    /* mpirun may print lines of its own around the result. */
    bool found = false;
    char text[1024];
    FILE *output = fdopen(ends[0], "r");
    while (output != NULL && fgets(text, sizeof text, output) != NULL) {
        if (read_mpi_result(text, r)) {
            found = true;
        } else {
            fputs(text, stderr);
        }
    }
    if (output != NULL) {
        fclose(output);
    }
    int status = 0;
    while (waitpid(child, &status, 0) == -1 && errno == EINTR) {
    }
    if (!found) {
        fprintf(stderr, "speedup: %s with %d processes gave no result (status %d)\n", program, processes,
                WIFEXITED(status) ? WEXITSTATUS(status) : -1);
    }
    return found;
}
