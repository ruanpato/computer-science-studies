# Builds every data structures program into build/ and runs the tests. A warning stops the build, except for
# the files listed in tests/known-warnings.txt.
#   make          build all
#   make test     build all, then run each program on its inputs in tests/ and compare (run-tests.sh), and run
#                 the unit tests and the demo
#   make clean    remove build/
CFLAGS ?= -std=c11 -Wall -Wextra -Wpedantic
LDLIBS ?= -lm
KNOWN_WARNINGS := $(shell cat tests/known-warnings.txt 2>/dev/null)
werror = $(if $(filter $(1),$(KNOWN_WARNINGS)),,-Werror)

SINGLE := $(wildcard avl-tree/*.c binary-search/*.c binary-search-tree/*.c circular-linked-list/*.c \
            doubly-linked-list/*.c hashing/*.c pointers-and-dynamic-allocation/*.c singly-linked-list/*.c \
            sorting/*.c stack/*.c)
DOMINO := domino-game/main.c domino-game/domino.c domino-game/piece_list.c
PROGRAMS := $(patsubst %.c,build/%,$(SINGLE)) build/domino-game/domino

# The structures with an interface in a header, their programs and their unit tests.
QUEUE := queue-and-deque/circular_array.c queue-and-deque/queue.c
DEQUE := queue-and-deque/circular_array.c queue-and-deque/deque.c
HEADERS := $(wildcard common/*.h queue-and-deque/*.h tests/*.h)
PROGRAMS += build/queue-and-deque/queues
UNIT_TESTS := build/queue-and-deque/tests/queue_and_deque_test
MEMCHECK := $(shell command -v valgrind > /dev/null 2>&1 && echo valgrind --quiet --leak-check=full --error-exitcode=99)
build_sources = $(CC) $(CFLAGS) -Werror $(1) -o $@ $(filter %.c %.o,$^) $(LDLIBS)

all: $(PROGRAMS) build/tests/fixed-time.so

build/%: %.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) $(call werror,$<) -o $@ $< $(LDLIBS)

build/domino-game/domino: $(DOMINO) domino-game/domino.h domino-game/piece_list.h
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) $(call werror,$(DOMINO)) -o $@ $(DOMINO) $(LDLIBS)

build/queue-and-deque/queues: queue-and-deque/queues.c common/console.c $(sort $(QUEUE) $(DEQUE)) $(HEADERS)
	@mkdir -p $(dir $@)
	$(call build_sources)

# The unit tests and the structures they test take their memory from tests/check_malloc.c, which can run out of it.
build/tests/check_malloc.o: tests/check_malloc.c tests/check_malloc.h
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -Werror -c -o $@ $<

build/queue-and-deque/tests/queue_and_deque_test: $(sort $(QUEUE) $(DEQUE))
$(UNIT_TESTS): build/%: %.c build/tests/check_malloc.o $(HEADERS)
	@mkdir -p $(dir $@)
	$(call build_sources,-Dmalloc=check_malloc -Drealloc=check_realloc)

build/tests/fixed-time.so: tests/fixed-time.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -Werror -shared -fPIC -o $@ $<

test: all $(UNIT_TESTS)
	sh run-tests.sh
	@for unit in $(UNIT_TESTS); do $(MEMCHECK) $$unit || exit 1; done
	@sh demo.sh > /dev/null && echo "demo: every step prints what it should."

clean:
	rm -rf build

.PHONY: all test clean
