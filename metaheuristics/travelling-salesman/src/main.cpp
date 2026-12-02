// Command tsp. Run tsp help for the commands.
#include "cli.hpp"

#include <cstdlib>
#include <iostream>
#include <string>
#include <unistd.h>
#include <vector>

int main(int argc, char **argv) {
    const bool terminal = isatty(STDOUT_FILENO) != 0;
    const char *no_color = std::getenv("NO_COLOR");
    const bool colour = terminal && (no_color == nullptr || *no_color == '\0');
    return run_command(std::vector<std::string>(argv + 1, argv + argc),
                       {std::cout, std::cerr, colour, terminal});
}
