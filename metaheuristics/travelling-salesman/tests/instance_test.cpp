// The TSPLIB format, its distance functions and its mistakes.
#include "check.hpp"
#include "instance.hpp"
#include "random.hpp"

#include <algorithm>
#include <cmath>

namespace {

int measure(const std::string &type, Point a, Point b) {
    return tsplib_distance(type, a, b);
}

// The distance on the sphere by another formula, the one of haversines, with the minutes as sixtieths of a
// degree.
double haversine(const Point &a, const Point &b) {
    const double pi = std::acos(-1.0);
    const auto radians = [&](double x) {
        const double degrees = std::trunc(x);
        return (degrees + (x - degrees) * 100 / 60) * pi / 180;
    };
    const double p = radians(a.x), q = radians(b.x), l = radians(a.y) - radians(b.y);
    const double h =
        std::pow(std::sin((p - q) / 2), 2) + std::cos(p) * std::cos(q) * std::pow(std::sin(l / 2), 2);
    return 2 * 6378.388 * std::asin(std::sqrt(h));
}

ParseError mistake(const std::string &text, bool tour = false) {
    try {
        if (tour)
            parse_tour(text);
        else
            parse_instance(text);
    } catch (const ParseError &error) {
        return error;
    }
    return ParseError(0, "no mistake was found");
}

const std::string header = "NAME : x\nTYPE : TSP\nDIMENSION : 4\n";

} // namespace

TEST("the distance functions of TSPLIB round as its manual says") {
    CHECK(measure("EUC_2D", {0, 0, 0}, {3, 4, 0}) == 5);
    CHECK(measure("EUC_2D", {0, 0, 0}, {1, 1, 0}) == 1) << "1.41 goes down";
    CHECK(measure("EUC_2D", {0, 0, 0}, {1.5, 0, 0}) == 2) << "a half goes up";
    CHECK(measure("EUC_2D", {-1, -1, 0}, {-4, 3, 0}) == 5);
    CHECK(measure("EUC_3D", {0, 0, 0}, {2, 3, 6}) == 7);
    CHECK(measure("MAN_2D", {0, 0, 0}, {1.2, -1.2, 0}) == 2) << "2.4 is rounded after the sum";
    CHECK(measure("MAN_3D", {0, 0, 0}, {1, -2, 3}) == 6);
    CHECK(measure("MAX_2D", {0, 0, 0}, {1.2, -2.6, 0}) == 3);
    CHECK(measure("MAX_3D", {0, 0, 0}, {1, -2, 4.4}) == 4);
    CHECK(measure("CEIL_2D", {0, 0, 0}, {3, 4, 0}) == 5) << "a whole distance stays";
    CHECK(measure("CEIL_2D", {0, 0, 0}, {1, 1, 0}) == 2) << "any other goes up";
    CHECK(measure("ATT", {0, 0, 0}, {9, 3, 0}) == 3) << "the root of 90/10 is whole";
    CHECK(measure("ATT", {0, 0, 0}, {10, 0, 0}) == 4) << "3.16 goes up";
    CHECK(measure("ATT", {0, 0, 0}, {5, 5, 0}) == 3) << "2.24 goes up";
}

TEST("a geographical coordinate is in degrees and minutes, and the distance is at most 2 km from another "
     "formula") {
    CHECK(measure("GEO", {0, 0, 0}, {0, 1, 0}) == 112)
        << "one degree on the equator is 111.3 km, and one is added";
    CHECK(measure("GEO", {0, 0, 0}, {0, 0.30, 0}) == 56) << "thirty minutes are half of it";
    CHECK(measure("GEO", {0, 0, 0}, {0, -0.30, 0}) == 56) << "also to the west";
    CHECK(measure("GEO", {0, 0, 0}, {0, 1.30, 0}) == 167) << "a degree and a half";
    CHECK(measure("GEO", {10.5, 20.5, 0}, {10.5, 20.5, 0}) == 1)
        << "by the formula, a city is 1 km from itself";
    Random random(1);
    const auto coordinate = [&](int most) {
        const int degrees = random.below(most), minutes = random.below(60);
        return (random.below(2) == 0 ? 1 : -1) * (degrees + minutes / 100.0);
    };
    for (int i = 0; i < 2000; i++) {
        const Point a = {coordinate(90), coordinate(180), 0}, b = {coordinate(90), coordinate(180), 0};
        CHECK(std::abs(measure("GEO", a, b) - haversine(a, b)) <= 2) << a.x << a.y << b.x << b.y;
    }
}

TEST("the same distances in each of the nine matrix formats give the same instance") {
    const std::vector<std::vector<int>> m = {{0, 3, 5, 9}, {3, 0, 4, 8}, {5, 4, 0, 7}, {9, 8, 7, 0}};
    for (const std::string format :
         {"FULL_MATRIX", "UPPER_ROW", "LOWER_ROW", "UPPER_DIAG_ROW", "LOWER_DIAG_ROW", "UPPER_COL",
          "LOWER_COL", "UPPER_DIAG_COL", "LOWER_DIAG_COL"}) {
        const bool diagonal = contains(format, "DIAG"), upper = contains(format, "UPPER");
        std::string text = header + "EDGE_WEIGHT_TYPE : EXPLICIT\nEDGE_WEIGHT_FORMAT : " + format +
                           "\nEDGE_WEIGHT_SECTION\n";
        for (int i = 0; i < 4; i++) {
            for (int j = 0; j < 4; j++) {
                // In a format by columns, i is the column and j the row.
                const int row = contains(format, "COL") ? j : i, column = contains(format, "COL") ? i : j;
                if (format == "FULL_MATRIX" || (row == column ? diagonal : upper == (row < column)))
                    text += " " + std::to_string(m[row][column]) + (j % 2 == 1 ? "\n" : "");
            }
        }
        const Instance instance = parse_instance(text + "\nEOF\n");
        for (int a = 0; a < 4; a++) {
            for (int b = 0; b < 4; b++)
                CHECK(instance.distance(a, b) == m[a][b]) << format << a << b << instance.distance(a, b);
        }
        CHECK(instance.map().empty());
    }
}

TEST("an instance that is written and read again is the same") {
    for (const std::string type : {"EUC_2D", "EUC_3D", "GEO", "ATT"}) {
        Instance instance(5);
        instance.name = "tapir";
        instance.comment = "five tapirs";
        instance.points = {{1.25, -2, 3}, {1e6, 4.125, 0}, {0.1, 0.2, 0.3}, {60.30, 59.59, 2}, {7, 7, 7}};
        instance.measure(type);
        const Instance again = parse_instance(format_instance(instance));
        CHECK(again.name == "tapir" && again.comment == "five tapirs" && again.weight_type == type);
        for (int a = 0; a < 5; a++) {
            for (int b = 0; b < 5; b++)
                CHECK(again.distance(a, b) == instance.distance(a, b)) << type << a << b;
        }
    }
}

TEST("a file in another layout is read: no blanks before the colon, cities out of order, no EOF, points for "
     "a drawing") {
    const Instance points =
        parse_instance("NAME: x\r\nTYPE: TSP (an old one)\r\nCOMMENT: one\r\nCOMMENT: two\r\n"
                       "DIMENSION: 3\r\nEDGE_WEIGHT_TYPE: EUC_2D\r\n\r\nNODE_COORD_SECTION\r\n"
                       " 3 0 10\r\n 1 0.0e+00 0\r\n 2 3.0e+01 4.0E1\r\n");
    CHECK(points.distance(0, 1) == 50 && points.distance(0, 2) == 10 && points.comment == "one two");
    const Instance drawn =
        parse_instance("DIMENSION : 3\nEDGE_WEIGHT_TYPE : EXPLICIT\nEDGE_WEIGHT_FORMAT : UPPER_ROW\n"
                       "DISPLAY_DATA_TYPE : TWOD_DISPLAY\nEDGE_WEIGHT_SECTION\n1 2\n3\nDISPLAY_DATA_SECTION\n"
                       "1 0 0\n2 1 1\n3 2 0\nEOF\nwhat comes after the end does not matter");
    CHECK(drawn.distance(1, 2) == 3 && drawn.map().size() == 3 && drawn.map()[1].y == 1);
}

TEST("a mistake in a file is named with its line") {
    const std::string points = header + "EDGE_WEIGHT_TYPE : EUC_2D\nNODE_COORD_SECTION\n";
    const std::string full =
        header + "EDGE_WEIGHT_TYPE : EXPLICIT\nEDGE_WEIGHT_FORMAT : FULL_MATRIX\nEDGE_WEIGHT_SECTION\n";
    const struct {
        std::string text;
        int line;
        std::string message;
    } cases[] = {
        {"", 1, "there is no DIMENSION"},
        {"DIMENSION : four\n", 1, "DIMENSION is a whole number from 3 to 5000"},
        {"DIMENSION : 2\n", 1, "from 3 to 5000"},
        {"DIMENSION : 5001\n", 1, "from 3 to 5000"},
        {"NAME : x\nTYPE : ATSP\n", 2, "the type is ATSP, and only TSP is read"},
        {"NAME : x\nCOLOUR : blue\n", 2, "\"COLOUR\" is not a keyword"},
        {"NAME : x\nNODE_COORD_SECTION\n", 2, "DIMENSION has to come before NODE_COORD_SECTION"},
        {header, 3, "there is no EDGE_WEIGHT_TYPE"},
        {header + "EDGE_WEIGHT_TYPE : EUC_2D\nEOF\n", 5, "there is no NODE_COORD_SECTION"},
        {header + "EDGE_WEIGHT_TYPE : EXPLICIT\n", 4, "there is no EDGE_WEIGHT_SECTION"},
        {header + "EDGE_WEIGHT_TYPE : XRAY1\nNODE_COORD_SECTION\n1 1 1\n2 1 1\n3 1 1\n4 1 1\n", 4,
         "the distance function XRAY1 is not known"},
        {header + "FIXED_EDGES_SECTION\n1 2\n-1\n", 4, "is not part of a plain symmetric instance"},
        {points + "1 0 0\n2 0 1\n3 1\n", 8, "ends too soon"},
        {points + "1 0 0\n2 0 north\n", 7, "\"north\" is not a number"},
        {points + "1 0 0\n5 0 0\n", 7, "city 5 is not from 1 to 4"},
        {points + "1 0 0\n1 0 0\n", 7, "city 1 comes twice"},
        {points + "1 0 0\n2 0 0\n3 0 0\n4 0 0 9\n", 9, "\"9\" comes after the last number"},
        {full + "0 1 2 3\n1 0 2 3\n2 2 0 3\n4 3 3 0\n", 10,
         "the distances from 4 to 1 and back are different"},
        {full + "0 1 -2 3\n", 7, "a distance cannot be negative"},
        {full + "0 1.5 2 3\n", 7, "has to be whole"},
        {header + "EDGE_WEIGHT_TYPE : EXPLICIT\nEDGE_WEIGHT_SECTION\n0\n", 5,
         "EDGE_WEIGHT_FORMAT is missing"},
        {header + "EDGE_WEIGHT_TYPE : EXPLICIT\nEDGE_WEIGHT_FORMAT : SPIRAL\nEDGE_WEIGHT_SECTION\n0\n", 6,
         "EDGE_WEIGHT_FORMAT SPIRAL is not known"},
    };
    for (const auto &c : cases) {
        const ParseError error = mistake(c.text);
        CHECK(error.line == c.line && contains(error.what(), c.message))
            << error.line << error.what() << "for" << c.text;
    }
}

TEST("a tour is written and read again, and a wrong one is refused") {
    Instance instance(4);
    instance.points = {{0, 0, 0}, {0, 10, 0}, {10, 10, 0}, {10, 0, 0}};
    instance.measure("EUC_2D");
    const Tour tour = {2, 3, 0, 1};
    CHECK(check_tour(instance, tour) == 40);
    CHECK(check_tour(instance, {0, 2, 1, 3}) == 48) << "two sides and two diagonals of 14";
    CHECK(parse_tour(format_tour(tour, "square", "a walk")) == tour);
    CHECK(parse_tour("TOUR_SECTION\n3 4\n1 2 -1\n-1\n") == tour);
    CHECK(contains(message_of([&] { check_tour(instance, {0, 1, 2}); }), "the tour has 3 cities"));
    CHECK(contains(message_of([&] { check_tour(instance, {0, 1, 2, 2}); }), "visits city 3 twice"));
    CHECK(contains(message_of([&] { check_tour(instance, {0, 1, 2, 4}); }), "city 5 is not from 1 to 4"));
    CHECK(contains(mistake("TYPE : TSP\n", true).what(), "a tour has TOUR"));
    CHECK(contains(mistake("TYPE : TOUR\n", true).what(), "there is no TOUR_SECTION"));
    CHECK(contains(mistake("TOUR_SECTION\n1\n2\n", true).what(), "ends too soon"));
    CHECK(contains(mistake("TOUR_SECTION\n1\n0\n", true).what(), "a number from 1 up"));
}
