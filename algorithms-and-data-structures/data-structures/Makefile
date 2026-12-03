# Builds every data structures program into build/ and runs the tests. A warning stops the build, except for
# the files listed in tests/known-warnings.txt.
#   make          build all
#   make test     build all, then run each program on its inputs in tests/ and compare (run-tests.sh), and run
#                 the unit tests and the demo
#   make bench    measure the sorts and draw the charts, in build/sorting-bench/, in about 2 minutes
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
RED_BLACK := red-black-tree/red_black_tree.c $(QUEUE)
B_TREE := b-tree/b_tree.c $(QUEUE)
SORTS := sorting-bench/sorts.c heap/heap.c
HEADERS := $(wildcard common/*.h queue-and-deque/*.h heap/*.h red-black-tree/*.h b-tree/*.h \
             sorting-bench/*.h tests/*.h)
PROGRAMS += build/queue-and-deque/queues build/heap/priority_queue build/heap/heap_costs
PROGRAMS += build/red-black-tree/red_black_set build/red-black-tree/tree_comparison build/b-tree/b_tree_index
PROGRAMS += build/sorting-bench/sorting_bench
UNIT_TESTS := build/queue-and-deque/tests/queue_and_deque_test build/heap/tests/heap_test \
              build/red-black-tree/tests/red_black_tree_test build/b-tree/tests/b_tree_test \
              build/sorting-bench/tests/sorts_test
MEMCHECK := $(shell command -v valgrind > /dev/null 2>&1 && echo valgrind --quiet --leak-check=full --error-exitcode=99)
# INCLUDED names the sources that another one brings in with #include, and that are not compiled apart.
build_sources = $(CC) $(CFLAGS) -Werror $(1) -o $@ $(filter-out $(INCLUDED),$(filter %.c %.o,$^)) $(LDLIBS)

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

build/heap/priority_queue: heap/priority_queue.c heap/heap.c common/console.c common/tree_drawing.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(call build_sources)

build/heap/heap_costs: heap/heap_costs.c heap/heap.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(call build_sources)

build/red-black-tree/red_black_set: red-black-tree/red_black_set.c $(RED_BLACK) common/console.c \
                                    common/tree_drawing.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(call build_sources)

# -finstrument-functions lets the program count the rotations of the AVL tree, which it includes.
build/red-black-tree/tree_comparison: INCLUDED := avl-tree/avl_tree.c
build/red-black-tree/tree_comparison: red-black-tree/tree_comparison.c $(sort $(RED_BLACK) $(B_TREE)) \
                                      avl-tree/avl_tree.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(call build_sources,-O2 -finstrument-functions)

build/b-tree/b_tree_index: b-tree/b_tree_index.c $(B_TREE) common/console.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(call build_sources)

# The flag makes the compiler call a function before each comparison, which list_sorts.c uses to count those of the
# program that it includes. The object for the unit tests takes its memory from them.
LIST_SORTS := -O2 -fsanitize-coverage=trace-cmp
build/sorting-bench/list_sorts.o build/sorting-bench/tests/list_sorts.o: sorting-bench/list_sorts.c \
                                                                         sorting/product_sorting.c $(HEADERS)
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -Werror $(LIST_SORTS) -c -o $@ $<

build/sorting-bench/tests/list_sorts.o: LIST_SORTS += -Dmalloc=check_malloc

build/sorting-bench/sorting_bench: sorting-bench/sorting_bench.c $(SORTS) build/sorting-bench/list_sorts.o $(HEADERS)
	@mkdir -p $(dir $@)
	$(call build_sources,-O2)

# The unit tests and the structures they test take their memory from tests/check_malloc.c, which can run out of it.
build/tests/check_malloc.o: tests/check_malloc.c tests/check_malloc.h
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -Werror -c -o $@ $<

build/queue-and-deque/tests/queue_and_deque_test: $(sort $(QUEUE) $(DEQUE))
build/heap/tests/heap_test: heap/heap.c
build/red-black-tree/tests/red_black_tree_test: INCLUDED := red-black-tree/red_black_tree.c
build/red-black-tree/tests/red_black_tree_test: $(RED_BLACK)
build/b-tree/tests/b_tree_test: INCLUDED := b-tree/b_tree.c
build/b-tree/tests/b_tree_test: $(B_TREE)
build/sorting-bench/tests/sorts_test: $(SORTS) build/sorting-bench/tests/list_sorts.o
$(UNIT_TESTS): build/%: %.c build/tests/check_malloc.o $(HEADERS)
	@mkdir -p $(dir $@)
	$(call build_sources,-Dmalloc=check_malloc -Drealloc=check_realloc)

build/tests/fixed-time.so: tests/fixed-time.c
	@mkdir -p $(dir $@)
	$(CC) $(CFLAGS) -Werror -shared -fPIC -o $@ $<

test: all $(UNIT_TESTS)
	sh run-tests.sh
	@for unit in $(UNIT_TESTS); do $(MEMCHECK) $$unit || exit 1; done
	python3 -B sorting-bench/tests/test_bench.py
	@sh demo.sh > /dev/null && echo "demo: every step prints what it should."

bench: build/sorting-bench/sorting_bench
	sh sorting-bench/bench.sh

clean:
	rm -rf build

.PHONY: all test bench clean
