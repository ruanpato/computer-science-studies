# Builds speedup (sequential and OpenMP) and speedup-mpi (MPI) into build/, and runs the tests.
#   make        build the programs
#   make test   build, then run tests/run-tests.sh
#   make demo   play the scripted session
#   make clean  remove build/
MPICC ?= mpicc
CFLAGS ?= -O3 -g
WARNINGS := -Wall -Wextra -Wpedantic -Wshadow
# -ffp-contract=off keeps a product and a sum as two operations with two roundings, on every processor.
STANDARD := -std=c11 -D_POSIX_C_SOURCE=200809L -ffp-contract=off
ALL_CFLAGS := $(STANDARD) $(WARNINGS) $(CFLAGS) -MMD -MP

# The loops and what both programs use.
COMMON := input matrix memory options scan stats
SPEEDUP := speedup matrix_openmp scan_openmp measure measurement launch lessons report chart
SPEEDUP_MPI := speedup_mpi matrix_mpi scan_mpi mpi_common

object = $(patsubst %,build/%.o,$(1))

all: build/speedup build/speedup-mpi

build/speedup: $(call object,$(SPEEDUP) $(COMMON))
	$(CC) $(CFLAGS) -fopenmp -o $@ $^ -lm

build/speedup-mpi: $(call object,$(SPEEDUP_MPI) $(COMMON))
	$(MPICC) $(CFLAGS) -o $@ $^ -lm

$(call object,$(SPEEDUP) $(COMMON)): build/%.o: src/%.c Makefile
	@mkdir -p build
	$(CC) $(ALL_CFLAGS) -fopenmp -c -o $@ $<

$(call object,$(SPEEDUP_MPI)): build/%.o: src/%.c Makefile
	@mkdir -p build
	$(MPICC) $(ALL_CFLAGS) -c -o $@ $<

test: all
	sh tests/run-tests.sh

demo: all
	sh demo.sh

clean:
	rm -rf build

.PHONY: all test demo clean

-include $(wildcard build/*.d)
