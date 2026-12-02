// Instances of the travelling salesman problem in the TSPLIB format, and their tours.
#pragma once

#include <cstdint>
#include <stdexcept>
#include <string>
#include <vector>

// A tour is the list of the cities, from 0, in the order of the visit. It goes back from the last to the
// first.
using Tour = std::vector<int>;

// A mistake in a file, with the line it is on.
struct ParseError : std::runtime_error {
    int line;
    ParseError(int line, const std::string &message) : std::runtime_error(message), line(line) {}
};

struct Point {
    double x = 0, y = 0, z = 0;
};

// The largest number of cities: the distances are kept in a table of 4 n² bytes.
constexpr int max_cities = 5000;

class Instance {
  public:
    std::string name;
    std::string comment;
    std::string weight_type;    // EDGE_WEIGHT_TYPE of the file
    std::vector<Point> points;  // the coordinates; empty when the file has none
    std::vector<Point> display; // the coordinates for a drawing; empty when there are none

    Instance(int cities) : cities_(cities), table_(static_cast<std::size_t>(cities) * cities, 0) {}

    int cities() const {
        return cities_;
    }
    int distance(int a, int b) const {
        return table_[static_cast<std::size_t>(a) * cities_ + b];
    }
    void set_distance(int a, int b, int d) {
        table_[static_cast<std::size_t>(a) * cities_ + b] = d;
        table_[static_cast<std::size_t>(b) * cities_ + a] = d;
    }
    // Fills the table from the points by one of the distance functions of TSPLIB.
    void measure(const std::string &type);

    // Where a drawing puts each city: the points for drawings, or the coordinates; empty when there are
    // neither.
    const std::vector<Point> &map() const {
        return display.empty() ? points : display;
    }

  private:
    int cities_;
    std::vector<int> table_;
};

// The distance between two points by one of the functions of TSPLIB: EUC_2D, EUC_3D, MAX_2D, MAX_3D, MAN_2D,
// MAN_3D, CEIL_2D, GEO and ATT.
int tsplib_distance(const std::string &type, const Point &a, const Point &b);

// Reads a symmetric instance in the TSPLIB format.
Instance parse_instance(const std::string &text);

// Writes an instance with coordinates in the TSPLIB format.
std::string format_instance(const Instance &instance);

// Reads the first tour of a file in the TSPLIB format.
Tour parse_tour(const std::string &text);

std::string format_tour(const Tour &tour, const std::string &name, const std::string &comment);

// The length of a tour, with the way back. Throws std::invalid_argument when the tour is not a permutation of
// the cities. The searches do not call this: it is what their answers are checked with.
std::int64_t check_tour(const Instance &instance, const Tour &tour);
