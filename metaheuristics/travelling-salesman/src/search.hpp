// The one interface of all the techniques: an instance, a seed and a budget go in, and the best tour and the
// log of the search come out.
//
// The budget is counted in one place. A technique does not see the instance: it asks a Search for distances,
// and each answer is a *read*. A cost computation is the cost of computing the length of a tour from nothing,
// n reads. Anything cheaper pays its part: the change that a 2-opt move makes takes 4 reads, or 4/n of a cost
// computation.
#pragma once

#include "instance.hpp"
#include "random.hpp"

#include <functional>
#include <map>
#include <string>
#include <vector>

// Thrown when a technique asks for a read that the budget does not have. It ends every search.
struct OutOfBudget {};

struct Improvement {
    std::int64_t reads; // how many reads had been made
    std::int64_t cost;  // the length of the best tour from here on
};

class Search {
  public:
    Random random;

    Search(const Instance &instance, std::uint64_t seed, std::int64_t budget,
           const std::map<std::string, double> &settings)
        : random(seed), instance_(instance), limit_(budget * instance.cities()), settings_(settings) {}

    int cities() const {
        return instance_.cities();
    }
    // The distance between two cities. Counts one read.
    int distance(int a, int b) {
        if (reads_ == limit_)
            throw OutOfBudget();
        reads_++;
        return instance_.distance(a, b);
    }
    // Counts reads of numbers that a technique keeps and that stand for distances. Without this, a technique
    // could copy the table once and go on for free.
    void charge(std::int64_t reads) {
        if (reads > limit_ - reads_) {
            reads_ = limit_;
            throw OutOfBudget();
        }
        reads_ += reads;
    }
    // The length of a tour. Counts n reads and one candidate.
    std::int64_t length(const Tour &tour) {
        std::int64_t sum = 0;
        for (std::size_t i = 0; i + 1 < tour.size(); i++)
            sum += distance(tour[i], tour[i + 1]);
        sum += distance(tour.back(), tour.front());
        count_candidate();
        return sum;
    }
    // Counts a candidate tour whose length became known, from nothing or by a change. The budget does not use
    // it.
    void count_candidate() {
        candidates_++;
    }
    // Takes note of a complete tour with its length. The best one is kept.
    void offer(const Tour &tour, std::int64_t length) {
        if (!best_.empty() && length >= cost_)
            return;
        best_ = tour;
        cost_ = length;
        log_.push_back({reads_, length});
        if (on_improvement)
            on_improvement(*this);
    }

    double setting(const std::string &name) const {
        return settings_.at(name);
    }
    // The part of the budget that is gone, from 0 to 1.
    double progress() const {
        return static_cast<double>(reads_) / static_cast<double>(limit_);
    }
    std::int64_t reads() const {
        return reads_;
    }
    std::int64_t candidates() const {
        return candidates_;
    }
    const Tour &best() const {
        return best_;
    }
    std::int64_t cost() const {
        return cost_;
    }
    const std::vector<Improvement> &log() const {
        return log_;
    }

    std::function<void(const Search &)> on_improvement; // called after each better tour, to show the progress

  private:
    const Instance &instance_;
    std::int64_t limit_;
    std::int64_t reads_ = 0;
    std::int64_t candidates_ = 0;
    const std::map<std::string, double> &settings_;
    Tour best_;
    std::int64_t cost_ = 0;
    std::vector<Improvement> log_;
};

struct Parameter {
    std::string name;
    double value; // when nothing else is asked for
    double least, most;
    bool whole;
    std::string help;
};

struct Technique {
    std::string name;
    std::string title;
    std::vector<Parameter> parameters;
    void (*search)(Search &);
};

// The techniques, from the simplest on.
const std::vector<Technique> &techniques();

// Throws std::invalid_argument, with the names there are, when there is none with this name.
const Technique &find_technique(const std::string &name);

struct Result {
    Tour tour;
    std::int64_t cost = 0;
    std::int64_t reads = 0;      // at most budget times the number of cities
    std::int64_t candidates = 0; // tours whose length became known, by a whole sum or by a change
    std::vector<Improvement> log;

    // The length of the best tour after some reads, or -1 when there was none yet.
    std::int64_t cost_after(std::int64_t reads) const;
};

using Settings = std::map<std::string, double>;

// Runs a technique. The same instance, seed, budget and settings give the same result. The budget is in cost
// computations. Settings that are not given have the values of the technique. Throws std::invalid_argument
// for a setting that does not exist or is out of its range, and for a budget that ends before the first tour.
Result run(const Technique &technique, const Instance &instance, std::uint64_t seed, std::int64_t budget,
           const Settings &settings = {},
           const std::function<void(const Search &)> &on_improvement = nullptr);
