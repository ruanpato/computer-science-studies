// Instances for the tests.
#pragma once

#include "instance.hpp"
#include "random.hpp"

// Cities anywhere in a square, some of them in the same place.
inline Instance random_points(int n, std::uint64_t seed) {
    Random random(seed);
    Instance instance(n);
    for (int i = 0; i < n; i++) {
        instance.points.push_back({1.0 * random.below(200), 1.0 * random.below(200), 0});
        if (i > 4 && random.below(5) == 0)
            instance.points.back() = instance.points[random.below(i)];
    }
    instance.measure("EUC_2D");
    return instance;
}

// Distances that no map has: a detour can be shorter than the straight way.
inline Instance random_matrix(int n, std::uint64_t seed) {
    Random random(seed);
    Instance instance(n);
    instance.weight_type = "EXPLICIT";
    for (int a = 0; a < n; a++) {
        for (int b = a + 1; b < n; b++)
            instance.set_distance(a, b, random.below(100));
    }
    return instance;
}
