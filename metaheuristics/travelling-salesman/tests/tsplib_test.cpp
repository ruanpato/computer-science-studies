// The files of TSPLIB, which the Makefile unpacks to build/tsplib/ when they were fetched. Without them,
// these tests are skipped.
#include "check.hpp"
#include "instance.hpp"
#include "reference.hpp"
#include "search.hpp"

#include <filesystem>
#include <fstream>
#include <iterator>
#include <numeric>
#include <set>

namespace {

const std::string folder = "build/tsplib/";

bool missing() {
    if (std::filesystem::exists(folder + "unpacked"))
        return false;
    skipped() = "fetch the instances with: uv run tools/fetch_dataset.py tsplib-symmetric";
    return true;
}

std::string content(const std::string &file) {
    std::ifstream in(folder + file, std::ios::binary);
    return std::string(std::istreambuf_iterator<char>(in), {});
}

Instance instance(const std::string &name) {
    return parse_instance(content(name + ".tsp"));
}

// The length of the tour that visits the cities in the order of their numbers.
std::int64_t canonical(const Instance &instance) {
    Tour tour(instance.cities());
    std::iota(tour.begin(), tour.end(), 0);
    return check_tour(instance, tour);
}

} // namespace

TEST("the canonical tours of TSPLIB have the lengths of its manual, for EUC_2D, GEO and ATT") {
    if (missing())
        return;
    CHECK(canonical(instance("pcb442")) == 221440) << canonical(instance("pcb442"));
    CHECK(canonical(instance("gr666")) == 423710) << canonical(instance("gr666"));
    CHECK(canonical(instance("att532")) == 309636) << canonical(instance("att532"));
}

TEST("every instance of TSPLIB is read, or refused with the reason, and its optimal tour has the published "
     "length") {
    if (missing())
        return;
    const std::set<std::string> large = {"brd14051", "d15112", "d18512",  "pla7397", "pla33810",
                                         "pla85900", "rl5915", "rl11849", "rl5934",  "usa13509"};
    int read = 0, tours = 0;
    for (const auto &entry : std::filesystem::directory_iterator(folder)) {
        if (entry.path().extension() != ".tsp")
            continue;
        const std::string name = entry.path().stem().string();
        if (large.count(name) > 0 || name == "linhp318") {
            const std::string reason = name == "linhp318" ? "FIXED_EDGES_SECTION" : "from 3 to 5000";
            CHECK(contains(message_of([&] { instance(name); }), reason)) << name;
            continue;
        }
        const Instance i = instance(name);
        const auto optimum = known_optimum(i);
        CHECK(optimum && optimum->source == "published") << name;
        CHECK(canonical(i) >= optimum->length) << name;
        read++;
        const std::string tour = name + ".opt.tour";
        if (std::filesystem::exists(folder + tour)) {
            const std::int64_t length = check_tour(i, parse_tour(content(tour)));
            CHECK(length == optimum->length) << name << length << optimum->length;
            tours++;
        }
    }
    CHECK(read == 100 && tours == 32) << read << tours;
}

TEST("the exact solution of the instances of TSPLIB that are small enough has the published length") {
    if (missing())
        return;
    for (const std::string name : {"burma14", "ulysses16", "gr17"}) {
        const Instance i = instance(name);
        CHECK(check_tour(i, solve_exactly(i)) == known_optimum(i)->length) << name;
    }
}

TEST("on instances of TSPLIB, no technique and no bound goes past the published optimum, and some techniques "
     "reach it") {
    if (missing())
        return;
    for (const std::string name : {"ulysses22", "bays29", "att48", "berlin52", "st70"}) {
        const Instance i = instance(name);
        const std::int64_t optimum = known_optimum(i)->length;
        CHECK(lower_bound(i, 500) <= optimum) << name << lower_bound(i, 500) << optimum;
        bool reached = false;
        for (const Technique &technique : techniques()) {
            for (std::uint64_t seed = 1; seed <= 3; seed++) {
                const Result r = run(technique, i, seed, 8000);
                CHECK(check_tour(i, r.tour) == r.cost && r.cost >= optimum)
                    << name << technique.name << r.cost;
                reached = reached || r.cost == optimum;
            }
        }
        CHECK(reached) << name;
    }
}
