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

# The same program with AddressSanitizer and UBSan, for the tests
checked:
	@ mkdir -p build/checked
	$(CC) $(CC_FLAGS) -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all \
		src/main.c $(C_SOURCE) -o build/checked/$(PROJ_NAME) -lpthread

objFolder:
	@ mkdir -p objects/services

clean:
	@ $(RM) ./objects/*.o ./objects/services $(PROJ_NAME) *~

.PHONY: all checked clean objFolder
