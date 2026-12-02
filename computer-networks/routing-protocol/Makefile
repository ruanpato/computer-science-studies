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
OBJ=$(subst .c,.o,$(subst src,objects,$(C_SOURCE)))

# Command used at clean target
RM=rm -rf

# Compilation
all: $(PROJ_NAME)

$(PROJ_NAME): $(OBJ) ./objects/main.o
	@ echo 'Building binary using GCC linker: $@'
	$(CC) $^ -o $@ -lpthread
	@ echo 'Finished building binary: $@'
	@ echo ' '

./objects/%.o: ./src/%.c $(H_SOURCE) | objFolder
	@ echo 'Building target using GCC compiler: $<'
	$(CC) -c $< $(CC_FLAGS) -o $@
	@ echo ' '

./objects/main.o: ./src/main.c $(H_SOURCE) | objFolder
	@ echo 'Building target using GCC compiler: $<'
	$(CC) -c $< $(CC_FLAGS) -o $@
	@ echo ' '

objFolder:
	@ mkdir -p objects/services

clean:
	@ $(RM) ./objects/*.o ./objects/services $(PROJ_NAME) *~

.PHONY: all clean objFolder
