PROJ_NAME=sockets-and-routing

# Compiler
CC=gcc

# Flags for compiler
CC_FLAGS=-std=gnu11   \
         -Wall        \
         -Wextra      \
         -Wpedantic   \
         -O3

# .c files
C_SOURCE=$(wildcard ./src/services/*.c)

# .h files
H_SOURCE=$(wildcard ./src/headers/*.h)

# Object files
OBJ=$(subst .c, .o, $(subst src,objects,$(C/SOURCE)))

# Command used at clean target
RM=rm -rf

# Compilation
all: $(PROJ_NAME)
@echo 'Building binary using GCC linker: $@'
$(CC) $^ -o $@
@echo 'Finished building binary: $@'
@echo ' '

./objects/%.o: ./src/%.c ./src/%.h
    @ echo 'Building target using GCC compiler: $<'
    $(CC) $< $(CC_FLAGS) -o $@
    @ echo ' '
 
./objects/main.o: ./src/main.c $(H_SOURCE)
    @ echo 'Building target using GCC compiler: $<'
    $(CC) $< $(CC_FLAGS) -o $@
    @ echo ' '
 
objFolder:
    @ mkdir -p objects
 
clean:
    @ $(RM) ./objects/*.o $(PROJ_NAME) *~
    @ rmdir objects
 
.PHONY: all clean
