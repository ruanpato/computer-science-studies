// Many runs, spread over the processors, and what they say together.
#pragma once

#include "search.hpp"

#include <string>
#include <vector>

// One run to do. The seed, and nothing else, decides its random numbers.
struct Job {
    const Instance *instance;
    const Technique *technique;
    std::uint64_t seed;
    std::int64_t budget;
    Settings settings;
};

// Runs the jobs on some threads and returns the results in the order of the jobs, which are the same for any
// number of threads. With 0 it uses as many as the machine has.
std::vector<Result> run_all(const std::vector<Job> &jobs, int threads = 0);

// What some numbers have in the middle: for an even number of them, the mean of the two.
double median(std::vector<double> values);

// How far a length is above another one, in per cent.
double gap(double length, double reference);

// One line per run, with a header: instance, cities, technique, seed, budget, reads, candidates, cost,
// reference and where the reference comes from.
std::string runs_csv(const std::vector<Job> &jobs, const std::vector<Result> &results);

// The best length of each run after equal parts of the budget, one line per run and part, with a header.
std::string curves_csv(const std::vector<Job> &jobs, const std::vector<Result> &results, int parts);
