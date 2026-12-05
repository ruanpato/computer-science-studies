// A player made of code. It knows only what the rules tell: it copies the match and tries each command on the
// copy.
#ifndef PILOT_H
#define PILOT_H

#include "rules.h"

enum command pilot(const struct game *game);

#endif
