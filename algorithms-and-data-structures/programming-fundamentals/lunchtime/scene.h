// Draws a session with characters, in a table that the terminal, the demo and the tests read.
#ifndef SCENE_H
#define SCENE_H

#include "session.h"
#include <stddef.h>
#include <stdint.h>

#define SCENE_ROWS 24
#define SCENE_COLUMNS 80
#define GLYPH_SIZE 5 // bytes of a character in UTF-8, counting the '\0'

enum tint { PLAIN, STRONG, GREY, RED, GREEN, YELLOW, CYAN, TINTS };

struct cell {
    uint32_t glyph; // a Unicode code point
    enum tint tint;
};

struct scene {
    struct cell cells[SCENE_ROWS][SCENE_COLUMNS];
};

struct scene draw_session(const struct session *session);

// Writes text in UTF-8 from a cell to the right. What does not fit is cut.
void put_text(struct scene *scene, int row, int column, enum tint tint, const char *text);

// Puts the character of a cell in text, in UTF-8 or in its nearest form in ASCII.
void write_glyph(uint32_t glyph, bool ascii, char text[GLYPH_SIZE]);

// The row of the scene as text, without the spaces at its end. The size has to be ROW_SIZE.
#define ROW_SIZE (SCENE_COLUMNS * (GLYPH_SIZE - 1) + 1)
void write_row(const struct scene *scene, int row, bool ascii, char text[ROW_SIZE]);

#endif
