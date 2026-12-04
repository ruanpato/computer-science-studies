/* Line charts as SVG: panels side by side with the same axes. The colours follow the light or dark theme of
   the reader, and each point has its values as a tooltip. */
#ifndef CHART_H
#define CHART_H

#include <stdbool.h>
#include <stddef.h>

enum { MAX_POINTS = 16, MAX_SERIES = 6, MAX_PANELS = 4, GREY = -1 };

typedef struct {
    const char *name;
    int colour; /* 0 to 2, or GREY for a line to compare with, which has no points */
    bool dashed;
    size_t count;
    double x[MAX_POINTS], y[MAX_POINTS]; /* x grows */
} series;

typedef struct {
    char title[96];
    size_t series_count;
    series series[MAX_SERIES]; /* the same names in each panel */
} panel;

typedef struct {
    const char *title, *subtitle, *x_label, *y_label;
    const panel *panels;
    size_t panel_count; /* at least one */
} chart;

/* Returns false after a message. */
bool write_chart(const char *path, const chart *c);

#endif
