#include "scene.h"
#include <stdio.h>
#include <string.h>

// The field of the rules becomes 60 columns and 18 rows, inside a frame.
#define UNITS_PER_COLUMN 8
#define UNITS_PER_ROW 20
#define COLUMNS (FIELD_WIDTH / UNITS_PER_COLUMN)
#define ROWS (FIELD_HEIGHT / UNITS_PER_ROW)
#define PANEL (COLUMNS + 4) // the first column of the panel
#define MESSAGE_ROW (ROWS + 2)
#define KEYS_ROW (ROWS + 4)
#define MESSAGE_STEPS (2 * STEPS_PER_SECOND)

static const char *const COURSE_NAMES[] = {"EXATAS", "HUMANAS"};
static const char *const BOSS_NAMES[] = {"DOUTOR BÓSON", "DONA PAUTA"};

// ---------------------------------------------------------------- text

// Reads one character of UTF-8 and moves the pointer past it. The texts of this file are all valid.
static uint32_t next_glyph(const char **text) {
    const unsigned char *c = (const unsigned char *)*text;
    int extra = *c < 0x80 ? 0 : *c < 0xE0 ? 1 : *c < 0xF0 ? 2 : 3;
    uint32_t glyph = extra == 0 ? *c : *c & (0x3F >> extra);
    for (int i = 1; i <= extra; i++)
        glyph = glyph << 6 | (c[i] & 0x3F);
    *text += extra + 1;
    return glyph;
}

static int text_width(const char *text) {
    int width = 0;
    while (*text != '\0') {
        next_glyph(&text);
        width++;
    }
    return width;
}

static void put_glyph(struct scene *scene, int row, int column, enum tint tint, uint32_t glyph) {
    if (row >= 0 && row < SCENE_ROWS && column >= 0 && column < SCENE_COLUMNS)
        scene->cells[row][column] = (struct cell){glyph, tint};
}

void put_text(struct scene *scene, int row, int column, enum tint tint, const char *text) {
    while (*text != '\0')
        put_glyph(scene, row, column++, tint, next_glyph(&text));
}

static void put_centred(struct scene *scene, int row, enum tint tint, const char *text) {
    put_text(scene, row, (SCENE_COLUMNS - text_width(text)) / 2, tint, text);
}

static uint32_t ascii_glyph(uint32_t glyph) {
    static const struct {
        uint32_t glyph;
        char ascii;
    } shapes[] = {{0x3C0, 'p'},  {0x2261, '#'}, {0x25CB, 'o'}, {0x263C, '*'}, {0xB6, '%'},
                  {0x2588, '#'}, {0x2591, '.'}, {0x2500, '-'}, {0x2502, '|'}, {0x250C, '+'},
                  {0x2510, '+'}, {0x2514, '+'}, {0x2518, '+'}, {0x2506, ':'}, {0x25BA, '>'}};
    // The letters from U+00C0 to U+00FF, without their accents.
    static const char letters[] = "AAAAAAACEEEEIIIIDNOOOOOxOUUUUYTsaaaaaaaceeeeiiiidnooooo/ouuuuyty";
    if (glyph < 0x80)
        return glyph;
    if (glyph >= 0xC0 && glyph <= 0xFF)
        return (unsigned char)letters[glyph - 0xC0];
    for (size_t i = 0; i < sizeof shapes / sizeof shapes[0]; i++)
        if (shapes[i].glyph == glyph)
            return (unsigned char)shapes[i].ascii;
    return '?';
}

void write_glyph(uint32_t glyph, bool ascii, char text[GLYPH_SIZE]) {
    int length = 0;
    if (ascii)
        glyph = ascii_glyph(glyph);
    if (glyph < 0x80) {
        text[length++] = (char)glyph;
    } else if (glyph < 0x800) {
        text[length++] = (char)(0xC0 | glyph >> 6);
        text[length++] = (char)(0x80 | (glyph & 0x3F));
    } else {
        text[length++] = (char)(0xE0 | glyph >> 12);
        text[length++] = (char)(0x80 | (glyph >> 6 & 0x3F));
        text[length++] = (char)(0x80 | (glyph & 0x3F));
    }
    text[length] = '\0';
}

void write_row(const struct scene *scene, int row, bool ascii, char text[ROW_SIZE]) {
    size_t length = 0, end = 0;
    for (int column = 0; column < SCENE_COLUMNS; column++) {
        uint32_t glyph = scene->cells[row][column].glyph;
        write_glyph(glyph, ascii, text + length);
        length += strlen(text + length);
        end = glyph == ' ' ? end : length;
    }
    text[end] = '\0';
}

// ---------------------------------------------------------------- the classroom

static int row_of(int y) {
    return 1 + y / UNITS_PER_ROW;
}

static int column_of(int x) {
    return 1 + x / UNITS_PER_COLUMN;
}

static void draw_frame(struct scene *scene, int top, int left, int bottom, int right, enum tint tint) {
    for (int column = left + 1; column < right; column++) {
        put_text(scene, top, column, tint, "─");
        put_text(scene, bottom, column, tint, "─");
    }
    for (int row = top + 1; row < bottom; row++) {
        put_text(scene, row, left, tint, "│");
        put_text(scene, row, right, tint, "│");
    }
    put_text(scene, top, left, tint, "┌");
    put_text(scene, top, right, tint, "┐");
    put_text(scene, bottom, left, tint, "└");
    put_text(scene, bottom, right, tint, "┘");
}

// Draws a figure of some rows of text around a point.
static void draw_figure(struct scene *scene, struct point at, struct size size, enum tint tint,
                        const char *const rows[]) {
    int top = row_of(at.y - size.height / 2 + UNITS_PER_ROW / 2);
    int left = column_of(at.x - size.width / 2 + UNITS_PER_COLUMN / 2);
    for (int i = 0; i < size.height / UNITS_PER_ROW; i++)
        put_text(scene, top + i, left, tint, rows[i]);
}

static void draw_student(struct scene *scene, const struct thrower *student) {
    static const char *const standing[] = {"(o=", "/|\\"}, *const fallen[] = {" . ", "x_="};
    enum tint tint = student->life == 0 ? GREY : student->life <= ANGRY_LIFE ? RED : PLAIN;
    draw_figure(scene, student->at, STUDENT_SIZE, tint, student->life == 0 ? fallen : standing);
}

static void draw_boss(struct scene *scene, const struct game *game) {
    static const char *const bosses[][3] = {{" %%% ", "(o_o)", "/[+]\\"}, {" ,;, ", "(^_^)", "/[=]\\"}};
    const struct thrower *boss = &game->throwers[BOSS];
    enum tint tint = is_boss_shielded(game) ? PLAIN : boss->life <= ANGRY_LIFE ? RED : YELLOW;
    draw_figure(scene, boss->at, BOSS_SIZE, tint, bosses[game->course]);
}

static void draw_projectile(struct scene *scene, const struct flight *flight, enum tint tint,
                            const char *text) {
    if (!flight->flying)
        return;
    int row = row_of(flight->at.y), column = column_of(flight->at.x);
    if (column <= COLUMNS && row <= ROWS)
        put_text(scene, row, column, tint, text);
}

static void draw_field(struct scene *scene, const struct game *game) {
    static const char *const player[] = {" O ", "/|\\"};
    static const char *const shots[] = {"π", "≡"}, *const boss_balls[] = {"☼", "¶"};
    draw_frame(scene, 0, 0, ROWS + 1, COLUMNS + 1, GREY);
    put_text(scene, 0, 3, STRONG, " LUNCHTIME ");
    for (int row = 1; row <= ROWS; row++)
        put_text(scene, row, column_of(DESKS) - 1, GREY, "┆");
    draw_boss(scene, game);
    for (int i = 0; i < STUDENTS; i++)
        draw_student(scene, &game->throwers[i]);
    draw_figure(scene, game->player.at, PLAYER_SIZE, CYAN, player);
    draw_projectile(scene, &game->shot, GREEN, shots[game->course]);
    for (int i = 0; i < THROWERS; i++) {
        const struct thrower *thrower = &game->throwers[i];
        draw_projectile(scene, &thrower->ball, thrower->from_boss ? YELLOW : STRONG,
                        thrower->from_boss ? boss_balls[game->course] : "○");
    }
}

// ---------------------------------------------------------------- the panel and the messages

static void draw_bar(struct scene *scene, int row, int column, int life, int most, enum tint tint) {
    for (int i = 0; i < most; i++)
        put_text(scene, row, column + i, i < life ? tint : GREY, i < life ? "█" : "░");
}

static enum tint life_tint(int life, int most) {
    return life * 3 <= most ? RED : life * 3 <= 2 * most ? YELLOW : GREEN;
}

static void draw_panel(struct scene *scene, const struct session *session) {
    const struct game *game = &session->game;
    char text[32];
    put_text(scene, 0, PANEL, STRONG, COURSE_NAMES[game->course]);
    if (session->watching)
        put_text(scene, 1, PANEL, GREY, "a máquina joga");
    put_text(scene, 3, PANEL, PLAIN, "Sua vida");
    draw_bar(scene, 4, PANEL, game->player.life, PLAYER_LIFE, life_tint(game->player.life, PLAYER_LIFE));
    put_text(scene, 6, PANEL, PLAIN, "Alunos de boné");
    for (int i = 0; i < STUDENTS; i++) {
        int life = game->throwers[i].life;
        draw_bar(scene, 7 + i, PANEL, life, STUDENT_LIFE, life <= ANGRY_LIFE ? RED : PLAIN);
        if (life == 0)
            put_text(scene, 7 + i, PANEL + STUDENT_LIFE + 1, GREY, "caiu");
    }
    put_text(scene, 12, PANEL, PLAIN, BOSS_NAMES[game->course]);
    draw_bar(scene, 13, PANEL, game->throwers[BOSS].life, BOSS_LIFE, is_boss_shielded(game) ? GREY : YELLOW);
    if (is_boss_shielded(game))
        put_text(scene, 14, PANEL, GREY, "com escolta");
    int seconds = game->steps / STEPS_PER_SECOND;
    snprintf(text, sizeof text, "Tempo  %d:%02d", seconds / 60 % 1000, seconds % 60);
    put_text(scene, 16, PANEL, PLAIN, text);
    snprintf(text, sizeof text, "Pontos %d", score(game));
    put_text(scene, 17, PANEL, PLAIN, text);
    if (session->best[game->course] > 0) {
        snprintf(text, sizeof text, "Melhor %d", session->best[game->course]);
        put_text(scene, 18, PANEL, GREY, text);
    }
}

static void draw_message(struct scene *scene, const struct game *game) {
    static const struct {
        enum tint tint;
        const char *text;
    } messages[] = {
        [NO_EVENT] = {PLAIN, "Passe pelos alunos de boné e chegue à chefia. O almoço está logo ali."},
        [PLAYER_HURT] = {RED, "Ai! Ande: eles jogam no lugar em que você está."},
        [STUDENT_HURT] = {GREEN, "Acertou!"},
        [STUDENT_FELL] = {YELLOW, "Menos um na fila. Agora a chefia joga por ele."},
        [BOSS_SHIELDED] = {YELLOW, "Não adianta: a chefia está protegida enquanto houver aluno de pé."},
        [BOSS_HURT] = {GREEN, "Na chefia! Dá para sentir o cheiro do feijão."},
    };
    enum event event = game->event;
    if (event != NO_EVENT && game->steps - game->event_step > MESSAGE_STEPS)
        return;
    put_text(scene, MESSAGE_ROW, 1, messages[event].tint, messages[event].text);
}

// A box in the middle of the field, with a title and lines of text.
static void draw_box(struct scene *scene, enum tint tint, const char *title, const char *const lines[],
                     int count) {
    int width = text_width(title);
    for (int i = 0; i < count; i++)
        width = text_width(lines[i]) > width ? text_width(lines[i]) : width;
    int height = count == 0 ? 1 : count + 2; // the title, an empty line and the others
    int top = 1 + (ROWS - height) / 2 - 1, left = 1 + (COLUMNS - width) / 2 - 3;
    for (int row = top; row <= top + height + 1; row++)
        for (int column = left; column <= left + width + 5; column++)
            put_text(scene, row, column, PLAIN, " ");
    draw_frame(scene, top, left, top + height + 1, left + width + 5, tint);
    put_text(scene, top + 1, left + 3 + (width - text_width(title)) / 2, tint, title);
    for (int i = 0; i < count; i++)
        put_text(scene, top + 3 + i, left + 3, PLAIN, lines[i]);
}

static void draw_ending(struct scene *scene, const struct session *session) {
    const struct game *game = &session->game;
    char time[64], points[64];
    int seconds = game->steps / STEPS_PER_SECOND;
    snprintf(time, sizeof time, "Tempo: %d:%02d   Vida: %d   Acertos: %d", seconds / 60, seconds % 60,
             game->player.life, game->hits);
    snprintf(points, sizeof points, "Pontos: %d%s", score(game),
             session->new_best ? "   (o melhor até agora)" : "");
    if (game->outcome == WON) {
        const char *const lines[] = {
            "No fim da fila existe, sim, uma coisa:", "outra fila. A da sobremesa.", "", time, points, "",
            "Enter: jogar de novo   Q: sair"};
        draw_box(scene, GREEN, "ALMOÇO GARANTIDO", lines, 7);
        return;
    }
    for (int row = 0; row < SCENE_ROWS; row++)
        for (int column = 0; column < SCENE_COLUMNS; column++)
            scene->cells[row][column].tint = GREY;
    const char *const lines[] = {"Sobrou o biscoito do fundo da mochila.", "", time, points, "",
                                 "Enter: jogar de novo   Q: sair"};
    draw_box(scene, RED, "PERDEU O ALMOÇO", lines, 6);
}

// ---------------------------------------------------------------- the screens

static void draw_opening(struct scene *scene, int screen) {
    static const char *const screens[OPENING_SCREENS][5] = {
        {"Ano-luz 12, hora 11:59.", "", "Entre a última aula e o primeiro prato",
         "existe um vazio que nenhuma nave atravessou.", "Nem mesmo com carteirinha."},
        {"L U N C H T I M E", "", "Parte 1", "", "A FILA SEM FIM"},
        {"Dizem que a fila do refeitório tem um fim.", "", "Quem foi ver não voltou para contar.",
         "Quem voltou já tinha almoçado", "e não quis conversa."},
    };
    for (int i = 0; i < 5; i++)
        put_centred(scene, 8 + i, screen == 1 && i == 0 ? YELLOW : CYAN, screens[screen][i]);
    put_centred(scene, SCENE_ROWS - 2, GREY, "Qualquer tecla pula a abertura   Q: sair");
}

static void draw_choice(struct scene *scene, const struct session *session) {
    static const char *const cards[][6] = {
        {"1. EXATAS", "", "Anda devagar.", "Atira: π, com todas as casas", "", "Chefe: Doutor Bóson"},
        {"2. HUMANAS", "", "Anda depressa.", "Atira: ≡, livro de 600 páginas", "", "Chefe: Dona Pauta"},
    };
    put_centred(scene, 2, YELLOW, "L U N C H T I M E");
    put_centred(scene, 4, PLAIN, "De que lado da fila você está?");
    for (int course = 0; course < 2; course++) {
        int left = 4 + course * 37;
        bool chosen = session->course == (enum course)course;
        draw_frame(scene, 6, left, 13, left + 34, chosen ? CYAN : GREY);
        for (int i = 0; i < 6; i++)
            put_text(scene, 7 + i, left + 3, chosen ? (i == 0 ? STRONG : PLAIN) : GREY, cards[course][i]);
        if (chosen)
            put_text(scene, 7, left + 1, CYAN, "►");
        if (session->best[course] > 0) {
            char text[32];
            snprintf(text, sizeof text, "melhor: %d", session->best[course]);
            put_text(scene, 13, left + 3, chosen ? PLAIN : GREY, text);
        }
    }
    put_text(scene, 15, 4, PLAIN,
             "Derrube os quatro alunos de boné. Só então a chefia começa a perder vida.");
    put_text(scene, 16, 4, PLAIN, "Cada um joga no lugar em que você está: não fique parado.");
    put_text(scene, 18, 4, PLAIN, "Setas: escolher   Enter: começar   V: ver a máquina jogar   Q: sair");
    put_text(scene, 20, 4, GREY, "Na partida: setas ou WASD andam, espaço faz parar, E ou H atira.");
    put_text(scene, 21, 4, GREY,
             "Um toque na seta basta: você anda até tocar outra, parar ou achar a parede.");
}

static void draw_match(struct scene *scene, const struct session *session) {
    static const char *const pause_lines[] = {"O feijão espera.", "Qualquer tecla: continuar   Q: desistir"};
    draw_field(scene, &session->game);
    draw_panel(scene, session);
    if (session->phase != OVER) {
        draw_message(scene, &session->game);
        put_text(scene, KEYS_ROW, 1, GREY,
                 session->watching
                     ? "P: pausa   Q: voltar"
                     : "Setas/WASD: andar   Espaço: parar   E/H: atirar   P: pausa   Q: desistir");
    }
    if (session->phase == READY) {
        char number[2] = {(char)('0' + countdown_number(session)), '\0'};
        draw_box(scene, YELLOW, number, NULL, 0);
    } else if (session->phase == PAUSED) {
        draw_box(scene, YELLOW, "PAUSA", pause_lines, 2);
    } else if (session->phase == OVER) {
        draw_ending(scene, session);
    }
}

struct scene draw_session(const struct session *session) {
    struct scene scene;
    for (int row = 0; row < SCENE_ROWS; row++)
        for (int column = 0; column < SCENE_COLUMNS; column++)
            scene.cells[row][column] = (struct cell){' ', PLAIN};
    if (session->phase == OPENING)
        draw_opening(&scene, opening_screen(session));
    else if (session->phase == CHOICE)
        draw_choice(&scene, session);
    else if (session->phase != CLOSED)
        draw_match(&scene, session);
    return scene;
}
