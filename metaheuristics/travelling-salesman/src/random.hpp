// Random numbers that are the same on every machine. The standard fixes what std::mt19937_64 gives, and not
// what its distributions do with it, so the distributions are here.
#pragma once

#include <cstdint>
#include <random>
#include <utility>
#include <vector>

class Random {
  public:
    explicit Random(std::uint64_t seed) : engine_(seed) {}

    // A whole number from 0 to n-1, each as likely as the others.
    int below(int n) {
        const std::uint64_t range = static_cast<std::uint64_t>(n);
        const std::uint64_t limit = UINT64_MAX - UINT64_MAX % range;
        std::uint64_t x = engine_();
        while (x >= limit)
            x = engine_();
        return static_cast<int>(x % range);
    }
    // A real number from 0 up to 1, without the 1.
    double real() {
        return static_cast<double>(engine_() >> 11) * 0x1.0p-53;
    }
    template <typename T> void shuffle(std::vector<T> &items) {
        for (int i = static_cast<int>(items.size()) - 1; i > 0; i--)
            std::swap(items[i], items[below(i + 1)]);
    }
    std::vector<int> permutation(int n) {
        std::vector<int> out(n);
        for (int i = 0; i < n; i++)
            out[i] = i;
        shuffle(out);
        return out;
    }

  private:
    std::mt19937_64 engine_;
};
