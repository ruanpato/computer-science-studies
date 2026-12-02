# Builds the echo servers and clients into build/.
#   make            build the programs
#   make checked    build them again in build/checked/, with AddressSanitizer and UBSan
#   make test       build both and run every test
#   make format     apply the .clang-format of the repository
#   make clean      remove build/
CC ?= cc
CFLAGS ?= -O2 -g
STANDARD := -std=c11 -Wall -Wextra -Wpedantic -D_POSIX_C_SOURCE=200809L -D_DEFAULT_SOURCE -D_DARWIN_C_SOURCE
SANITIZERS := -fsanitize=address,undefined -fno-sanitize-recover=all

PROGRAMS := tcp_echo_server tcp_echo_client udp_echo_server udp_echo_client
BUILD ?= build
HEADERS := $(wildcard src/*.h)
COMMON := $(BUILD)/net.o $(BUILD)/options.o

all: $(addprefix $(BUILD)/,$(PROGRAMS))

$(BUILD)/%.o: src/%.c $(HEADERS)
	@mkdir -p $(BUILD)
	$(CC) $(STANDARD) $(CFLAGS) -c -o $@ $<

$(BUILD)/tcp_echo_server: $(BUILD)/serve_poll.o $(BUILD)/serve_processes.o $(BUILD)/serve_threads.o

$(BUILD)/%: $(BUILD)/%.o $(COMMON)
	$(CC) $(CFLAGS) -o $@ $^ -lpthread

checked:
	@$(MAKE) --no-print-directory BUILD=build/checked CFLAGS="-O1 -g $(SANITIZERS)" all

test: all checked
	sh tests/run-tests.sh

format:
	clang-format -i src/*.c src/*.h

clean:
	rm -rf build

.SECONDARY:
.PHONY: all checked test format clean
