# Builds every Pascal solution of this folder into build/ with Free Pascal and checks the recorded outputs.
#   make          build all
#   make test     build all, then run every solution that has a recorded output (check-outputs.sh)
#   make clean    remove build/
FPCFLAGS ?= -l- -v0we -Sew
# Solutions that do not compile, left out of the build.
BROKEN := 2808.pas

SOURCES := $(filter-out $(BROKEN),$(wildcard *.pas))
PROGRAMS := $(patsubst %.pas,build/%,$(SOURCES))

all: $(PROGRAMS)

build/%: %.pas
	@mkdir -p build/units
	fpc $(FPCFLAGS) -FUbuild/units -o$@ $<

test: all
	sh check-outputs.sh

clean:
	rm -rf build

.PHONY: all test clean
