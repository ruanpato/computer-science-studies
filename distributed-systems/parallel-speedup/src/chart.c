#include "chart.h"

#include <errno.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

enum {
    PLOT_WIDTH = 280,
    PLOT_HEIGHT = 250,
    GAP = 46, /* between two panels, for the numbers of the axis */
    LEFT = 70,
    RIGHT = 24,
    TOP = 142,
    BOTTOM = 58,
    LEGEND_COLUMNS = 3,
    LEGEND_WIDTH = 185,
    NARROWEST = LEFT + LEGEND_COLUMNS * LEGEND_WIDTH + RIGHT
};

static const char *const style =
    ".chart { --surface: #fcfcfb; --ink: #0b0b0b; --muted: #52514e; --line: #e1e0dc;\n"
    "         --s0: #2a78d6; --s1: #eb6834; --s2: #1baf7a; }\n"
    "@media (prefers-color-scheme: dark) {\n"
    "  .chart { --surface: #1a1a19; --ink: #f0efec; --muted: #c3c2b7; --line: #383835;\n"
    "           --s0: #3987e5; --s1: #d95926; --s2: #199e70; }\n"
    "}\n"
    ".chart { font-family: system-ui, sans-serif; font-size: 13px; }\n"
    ".title { font-size: 17px; font-weight: 600; fill: var(--ink); }\n"
    ".name { fill: var(--ink); }\n"
    ".text { fill: var(--muted); }\n"
    ".grid { stroke: var(--line); stroke-width: 1; }\n"
    ".line { stroke-width: 2; stroke-linejoin: round; stroke-linecap: round; fill: none; }\n"
    ".grey { stroke: var(--muted); stroke-width: 1; }\n"
    ".dashed { stroke-dasharray: 6 5; }\n"
    ".dot { stroke: var(--surface); stroke-width: 2; }\n"
    ".hit { fill: transparent; }\n";

/* The ranges of the axes, the same for all panels. */
typedef struct {
    double x_low, x_high, y_top, y_step;
} axes;

static void put_text(FILE *out, const char *class, double x, double y, const char *anchor, const char *text) {
    fprintf(out, "<text class=\"%s\" x=\"%.1f\" y=\"%.1f\" text-anchor=\"%s\">", class, x, y, anchor);
    for (; *text != '\0'; text++) {
        if (*text == '<') {
            fputs("&lt;", out);
        } else if (*text == '&') {
            fputs("&amp;", out);
        } else {
            fputc(*text, out);
        }
    }
    fputs("</text>\n", out);
}

static axes find_axes(const chart *c) {
    axes a = {INFINITY, -INFINITY, 0.0, 1.0};
    for (size_t p = 0; p < c->panel_count; p++) {
        for (size_t k = 0; k < c->panels[p].series_count; k++) {
            const series *s = &c->panels[p].series[k];
            for (size_t i = 0; i < s->count; i++) {
                a.x_low = fmin(a.x_low, s->x[i]);
                a.x_high = fmax(a.x_high, s->x[i]);
                a.y_top = fmax(a.y_top, s->y[i]);
            }
        }
    }
    /* A step of 1, 2 or 5 times a power of ten, of which four or more fit. */
    if (a.y_top > 0.0) {
        double power = pow(10.0, floor(log10(a.y_top / 4.0)));
        double lead = a.y_top / 4.0 / power;
        a.y_step = power * (lead < 2.0 ? 1.0 : lead < 5.0 ? 2.0 : 5.0);
    }
    a.y_top = a.y_step * fmax(1.0, ceil(a.y_top / a.y_step - 1e-9));
    return a;
}

static double place_x(const axes *a, double left, double x) {
    return a->x_high > a->x_low ? left + (x - a->x_low) / (a->x_high - a->x_low) * PLOT_WIDTH : left;
}

static double place_y(const axes *a, double y) {
    return TOP + PLOT_HEIGHT - y / a->y_top * PLOT_HEIGHT;
}

static void put_line_class(FILE *out, const series *s) {
    fprintf(out, "class=\"line%s%s\"", s->colour == GREY ? " grey" : "", s->dashed ? " dashed" : "");
    if (s->colour != GREY) {
        fprintf(out, " stroke=\"var(--s%d)\"", s->colour);
    }
}

static void draw_panel(FILE *out, const panel *p, const axes *a, double left) {
    char number[32];
    put_text(out, "name", left, TOP - 14, "start", p->title);
    for (int i = 0; i * a->y_step <= a->y_top * 1.001; i++) {
        double y = place_y(a, i * a->y_step);
        fprintf(out, "<line class=\"grid\" x1=\"%.1f\" y1=\"%.1f\" x2=\"%.1f\" y2=\"%.1f\"/>\n", left, y,
                left + PLOT_WIDTH, y);
        snprintf(number, sizeof number, "%g", i * a->y_step);
        put_text(out, "text", left - 8, y + 4, "end", number);
    }
    /* The measured numbers of workers, except those without room for their digits. */
    double last = -100.0;
    for (size_t i = 0; i < p->series[0].count; i++) {
        double x = place_x(a, left, p->series[0].x[i]);
        if (x - last >= 22.0) {
            snprintf(number, sizeof number, "%g", p->series[0].x[i]);
            put_text(out, "text", x, TOP + PLOT_HEIGHT + 20, "middle", number);
            last = x;
        }
    }
    for (size_t k = 0; k < p->series_count; k++) {
        const series *s = &p->series[k];
        fputs("<polyline ", out);
        put_line_class(out, s);
        fputs(" points=\"", out);
        for (size_t i = 0; i < s->count; i++) {
            fprintf(out, "%s%.1f,%.1f", i == 0 ? "" : " ", place_x(a, left, s->x[i]), place_y(a, s->y[i]));
        }
        fputs("\"/>\n", out);
    }
    for (size_t k = 0; k < p->series_count; k++) {
        const series *s = &p->series[k];
        for (size_t i = 0; s->colour != GREY && i < s->count; i++) {
            double x = place_x(a, left, s->x[i]);
            double y = place_y(a, s->y[i]);
            fprintf(out, "<circle class=\"dot\" cx=\"%.1f\" cy=\"%.1f\" r=\"4\" fill=\"var(--s%d)\"/>\n", x,
                    y, s->colour);
            fprintf(out,
                    "<circle class=\"hit\" cx=\"%.1f\" cy=\"%.1f\" r=\"9\"><title>%s, %g workers: "
                    "%.2f</title></circle>\n",
                    x, y, s->name, s->x[i], s->y[i]);
        }
    }
}

bool write_chart(const char *path, const chart *c) {
    FILE *out = fopen(path, "w");
    if (out == NULL) {
        fprintf(stderr, "speedup: cannot write %s: %s\n", path, strerror(errno));
        return false;
    }
    axes a = find_axes(c);
    int plots = (int)c->panel_count * (PLOT_WIDTH + GAP) - GAP;
    int width = LEFT + plots + RIGHT > NARROWEST ? LEFT + plots + RIGHT : NARROWEST;
    int height = TOP + PLOT_HEIGHT + BOTTOM;
    fprintf(out,
            "<svg class=\"chart\" xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 %d %d\" width=\"%d\" "
            "height=\"%d\" "
            "role=\"img\">\n<title>%s</title>\n<style>\n%s</style>\n"
            "<rect width=\"%d\" height=\"%d\" fill=\"var(--surface)\"/>\n",
            width, height, width, height, c->title, style, width, height);
    put_text(out, "title", LEFT, 28, "start", c->title);
    put_text(out, "text", LEFT, 48, "start", c->subtitle);
    for (size_t k = 0; k < c->panels[0].series_count; k++) {
        const series *s = &c->panels[0].series[k];
        int x = LEFT + (int)(k % LEGEND_COLUMNS) * LEGEND_WIDTH;
        int y = 74 + (int)(k / LEGEND_COLUMNS) * 20;
        fputs("<line ", out);
        put_line_class(out, s);
        fprintf(out, " x1=\"%d\" y1=\"%d\" x2=\"%d\" y2=\"%d\"/>\n", x, y, x + 22, y);
        put_text(out, "name", x + 28, y + 4, "start", s->name);
    }
    for (size_t p = 0; p < c->panel_count; p++) {
        draw_panel(out, &c->panels[p], &a, LEFT + (double)p * (PLOT_WIDTH + GAP));
    }
    put_text(out, "text", LEFT + plots / 2.0, height - 12, "middle", c->x_label);
    fprintf(out,
            "<text class=\"text\" x=\"18\" y=\"%d\" text-anchor=\"middle\" transform=\"rotate(-90 18 "
            "%d)\">%s</text>\n",
            TOP + PLOT_HEIGHT / 2, TOP + PLOT_HEIGHT / 2, c->y_label);
    fputs("</svg>\n", out);
    bool good = !ferror(out);
    good = fclose(out) == 0 && good;
    if (!good) {
        fprintf(stderr, "speedup: cannot write all of %s\n", path);
    }
    return good;
}
