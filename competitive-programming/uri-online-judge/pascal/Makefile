# Builds every Pascal solution of this folder into build/ with Free Pascal and checks the recorded outputs.
#   make          build all
#   make test     build each solution and run it on its inputs (../check-solutions.sh)
#   make clean    remove build/
FPCFLAGS ?= -l- -v0we -Sew

SOURCES := $(wildcard *.pas)
PROGRAMS := $(patsubst %.pas,build/%,$(SOURCES))

all: $(PROGRAMS)

build/%: %.pas
	@mkdir -p build/units
	fpc $(FPCFLAGS) -FUbuild/units -o$@ $<

test:
	sh ../check-solutions.sh .

clean:
	rm -rf build

.PHONY: all test clean
