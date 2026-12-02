#include "instance.hpp"

#include <algorithm>
#include <cmath>
#include <map>
#include <sstream>

namespace {

// The rounding of TSPLIB: to the nearest whole number, with (int)(x + 0.5).
int nint(double x) {
    return static_cast<int>(x + 0.5);
}

// A coordinate DDD.MM, in degrees and minutes, in radians. The manual rounds the degrees to the nearest whole
// number and the FAQ of TSPLIB, which is later, cuts them off; the published optima were computed as in the
// FAQ.
double radians(double coordinate) {
    const double pi = 3.141592;
    const int degrees = static_cast<int>(coordinate);
    const double minutes = coordinate - degrees;
    return pi * (degrees + 5.0 * minutes / 3.0) / 180.0;
}

int geographical(const Point &a, const Point &b) {
    const double radius = 6378.388;
    const double latitude_a = radians(a.x), longitude_a = radians(a.y);
    const double latitude_b = radians(b.x), longitude_b = radians(b.y);
    const double q1 = std::cos(longitude_a - longitude_b);
    const double q2 = std::cos(latitude_a - latitude_b);
    const double q3 = std::cos(latitude_a + latitude_b);
    const double angle = std::acos(std::min(1.0, 0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3)));
    return static_cast<int>(radius * angle + 1.0);
}

int pseudo_euclidean(double dx, double dy) {
    const double r = std::sqrt((dx * dx + dy * dy) / 10.0);
    const int t = nint(r);
    return t < r ? t + 1 : t;
}

bool is_distance_function(const std::string &type) {
    static const std::vector<std::string> types = {"EUC_2D", "EUC_3D",  "MAX_2D", "MAX_3D", "MAN_2D",
                                                   "MAN_3D", "CEIL_2D", "GEO",    "ATT"};
    return std::find(types.begin(), types.end(), type) != types.end();
}

std::string trim(const std::string &text) {
    const auto first = text.find_first_not_of(" \t\r");
    if (first == std::string::npos)
        return "";
    return text.substr(first, text.find_last_not_of(" \t\r") - first + 1);
}

// The lines of a file, and the numbers of a section one by one.
class Reader {
  public:
    explicit Reader(const std::string &text) : stream_(text) {}

    // The next line that is not blank, or false at the end.
    bool line(std::string &out) {
        std::string raw;
        while (std::getline(stream_, raw)) {
            line_++;
            out = trim(raw);
            if (!out.empty())
                return true;
        }
        return false;
    }
    int number() const {
        return line_;
    }

    // The next word of a section, across lines.
    std::string word(const std::string &section) {
        std::string out;
        while (!(words_ >> out)) {
            std::string next;
            if (!line(next))
                throw ParseError(std::max(line_, 1), section + " ends too soon");
            words_ = std::istringstream(next);
        }
        return out;
    }
    double real(const std::string &section) {
        const std::string text = word(section);
        std::size_t used = 0;
        double value = 0;
        try {
            value = std::stod(text, &used);
        } catch (const std::exception &) {
        }
        if (used != text.size() || used == 0 || !std::isfinite(value))
            throw ParseError(line_, "\"" + text + "\" is not a number of " + section);
        return value;
    }
    int whole(const std::string &section) {
        const double value = real(section);
        if (value != std::floor(value) || std::abs(value) > 1e9)
            throw ParseError(line_, "a number of " + section + " has to be whole and up to 1000000000");
        return static_cast<int>(value);
    }
    // A section ends at the end of a line.
    void finish(const std::string &section) {
        std::string rest;
        if (words_ >> rest)
            throw ParseError(line_, "\"" + rest + "\" comes after the last number of " + section);
        words_ = std::istringstream();
    }

  private:
    std::istringstream stream_;
    std::istringstream words_;
    int line_ = 0;
};

// Splits "KEYWORD : value" or "KEYWORD" and returns the keyword.
std::string keyword(const std::string &line, std::string &value) {
    const auto colon = line.find(':');
    value = colon == std::string::npos ? "" : trim(line.substr(colon + 1));
    return trim(line.substr(0, colon));
}

// Reads a matrix of distances. A cell that comes twice has to be the same both times.
void read_weights(Reader &in, const std::string &format, Instance &instance) {
    const std::string section = "EDGE_WEIGHT_SECTION";
    const int n = instance.cities();
    const auto read = [&](int a, int b) {
        const int d = in.whole(section);
        if (a == b)
            return;
        if (d < 0)
            throw ParseError(in.number(), "a distance cannot be negative");
        instance.set_distance(a, b, d);
    };
    if (format == "FULL_MATRIX") {
        std::vector<int> row(n);
        for (int a = 0; a < n; a++) {
            for (int b = 0; b < n; b++) {
                const int d = in.whole(section);
                if (a != b && d < 0)
                    throw ParseError(in.number(), "a distance cannot be negative");
                if (b < a && d != instance.distance(b, a))
                    throw ParseError(in.number(), "the distances from " + std::to_string(a + 1) + " to " +
                                                      std::to_string(b + 1) + " and back are different");
                if (a < b)
                    instance.set_distance(a, b, d);
            }
        }
        in.finish(section);
        return;
    }
    const bool diagonal = format.find("DIAG") != std::string::npos;
    const bool upper = format.compare(0, 5, "UPPER") == 0;
    const bool by_row = format.size() > 3 && format.compare(format.size() - 3, 3, "ROW") == 0;
    static const std::vector<std::string> formats = {"UPPER_ROW",      "LOWER_ROW",     "UPPER_DIAG_ROW",
                                                     "LOWER_DIAG_ROW", "UPPER_COL",     "LOWER_COL",
                                                     "UPPER_DIAG_COL", "LOWER_DIAG_COL"};
    if (std::find(formats.begin(), formats.end(), format) == formats.end())
        throw ParseError(in.number(),
                         "EDGE_WEIGHT_FORMAT " + (format.empty() ? "is missing" : format + " is not known"));
    // A row of the upper triangle goes from the diagonal on, and so does a column of the lower one.
    for (int a = 0; a < n; a++) {
        if (upper == by_row) {
            for (int b = diagonal ? a : a + 1; b < n; b++)
                read(a, b);
        } else {
            for (int b = 0; b < (diagonal ? a + 1 : a); b++)
                read(a, b);
        }
    }
    in.finish(section);
}

std::vector<Point> read_points(Reader &in, const std::string &section, int n, bool three) {
    std::vector<Point> points(n);
    std::vector<bool> seen(n, false);
    for (int i = 0; i < n; i++) {
        const int city = in.whole(section);
        if (city < 1 || city > n)
            throw ParseError(in.number(),
                             "city " + std::to_string(city) + " is not from 1 to " + std::to_string(n));
        if (seen[city - 1])
            throw ParseError(in.number(), "city " + std::to_string(city) + " comes twice");
        seen[city - 1] = true;
        points[city - 1].x = in.real(section);
        points[city - 1].y = in.real(section);
        if (three)
            points[city - 1].z = in.real(section);
    }
    in.finish(section);
    return points;
}

} // namespace

int tsplib_distance(const std::string &type, const Point &a, const Point &b) {
    const double dx = a.x - b.x, dy = a.y - b.y, dz = a.z - b.z;
    if (type == "EUC_2D")
        return nint(std::sqrt(dx * dx + dy * dy));
    if (type == "EUC_3D")
        return nint(std::sqrt(dx * dx + dy * dy + dz * dz));
    if (type == "MAN_2D")
        return nint(std::abs(dx) + std::abs(dy));
    if (type == "MAN_3D")
        return nint(std::abs(dx) + std::abs(dy) + std::abs(dz));
    if (type == "MAX_2D")
        return std::max(nint(std::abs(dx)), nint(std::abs(dy)));
    if (type == "MAX_3D")
        return std::max({nint(std::abs(dx)), nint(std::abs(dy)), nint(std::abs(dz))});
    if (type == "CEIL_2D")
        return static_cast<int>(std::ceil(std::sqrt(dx * dx + dy * dy)));
    if (type == "GEO")
        return geographical(a, b);
    if (type == "ATT")
        return pseudo_euclidean(dx, dy);
    throw std::invalid_argument("there is no distance function " + type);
}

void Instance::measure(const std::string &type) {
    weight_type = type;
    for (int a = 0; a < cities_; a++) {
        for (int b = a + 1; b < cities_; b++)
            set_distance(a, b, tsplib_distance(type, points[a], points[b]));
    }
}

Instance parse_instance(const std::string &text) {
    Reader in(text);
    std::map<std::string, std::string> header;
    std::map<std::string, int> header_line;
    std::vector<Point> points, display;
    std::string line, value;
    Instance instance(0);
    bool sized = false, weighted = false;
    const auto need_size = [&](const std::string &section) {
        if (!sized)
            throw ParseError(in.number(), "DIMENSION has to come before " + section);
    };
    while (in.line(line)) {
        const std::string key = keyword(line, value);
        if (key == "EOF")
            break;
        if (key == "NODE_COORD_SECTION") {
            need_size(key);
            const std::string &type = header["EDGE_WEIGHT_TYPE"];
            const bool three = type.size() > 3 && type.compare(type.size() - 3, 3, "_3D") == 0;
            points = read_points(in, key, instance.cities(),
                                 three || header["NODE_COORD_TYPE"] == "THREED_COORDS");
        } else if (key == "DISPLAY_DATA_SECTION") {
            need_size(key);
            display = read_points(in, key, instance.cities(), false);
        } else if (key == "EDGE_WEIGHT_SECTION") {
            need_size(key);
            read_weights(in, header["EDGE_WEIGHT_FORMAT"], instance);
            weighted = true;
        } else if (key.size() > 8 && key.compare(key.size() - 8, 8, "_SECTION") == 0) {
            throw ParseError(in.number(), key + " is not part of a plain symmetric instance");
        } else if (key == "NAME" || key == "COMMENT" || key == "TYPE" || key == "DIMENSION" ||
                   key == "CAPACITY" || key == "EDGE_WEIGHT_TYPE" || key == "EDGE_WEIGHT_FORMAT" ||
                   key == "EDGE_DATA_FORMAT" || key == "NODE_COORD_TYPE" || key == "DISPLAY_DATA_TYPE") {
            if (key == "COMMENT" && !header[key].empty())
                value = header[key] + " " + value;
            header[key] = value;
            header_line[key] = in.number();
            if (key == "TYPE" && value.substr(0, value.find_first_of(" \t")) != "TSP")
                throw ParseError(in.number(),
                                 "the type is " + value + ", and only TSP is read: a symmetric instance");
            if (key == "DIMENSION") {
                std::size_t used = 0;
                int n = 0;
                try {
                    n = std::stoi(value, &used);
                } catch (const std::exception &) {
                }
                if (used != value.size() || n < 3 || n > max_cities)
                    throw ParseError(in.number(),
                                     "DIMENSION is a whole number from 3 to " + std::to_string(max_cities));
                instance = Instance(n);
                sized = true;
            }
        } else {
            throw ParseError(in.number(), "\"" + key + "\" is not a keyword of TSPLIB");
        }
    }
    const int last = std::max(in.number(), 1);
    if (!sized)
        throw ParseError(last,
                         "there is no DIMENSION: an instance starts with lines such as \"DIMENSION : 52\"");
    const std::string type = header["EDGE_WEIGHT_TYPE"];
    if (type.empty())
        throw ParseError(last, "there is no EDGE_WEIGHT_TYPE, which says how the distances are computed");
    instance.name = header["NAME"];
    instance.comment = header["COMMENT"];
    instance.display = display;
    instance.points = points;
    if (type == "EXPLICIT") {
        if (!weighted)
            throw ParseError(last, "EDGE_WEIGHT_TYPE is EXPLICIT, and there is no EDGE_WEIGHT_SECTION");
        instance.weight_type = type;
        return instance;
    }
    if (!is_distance_function(type))
        throw ParseError(header_line["EDGE_WEIGHT_TYPE"], "the distance function " + type + " is not known");
    if (points.empty())
        throw ParseError(last, "EDGE_WEIGHT_TYPE is " + type + ", and there is no NODE_COORD_SECTION");
    instance.measure(type);
    return instance;
}

std::string format_instance(const Instance &instance) {
    if (instance.points.empty())
        throw std::invalid_argument("only an instance with coordinates can be written");
    std::ostringstream out;
    out.precision(15);
    out << "NAME : " << instance.name << "\n";
    if (!instance.comment.empty())
        out << "COMMENT : " << instance.comment << "\n";
    out << "TYPE : TSP\nDIMENSION : " << instance.cities() << "\n";
    out << "EDGE_WEIGHT_TYPE : " << instance.weight_type << "\nNODE_COORD_SECTION\n";
    const bool three = instance.weight_type.find("_3D") != std::string::npos;
    for (int i = 0; i < instance.cities(); i++) {
        out << i + 1 << " " << instance.points[i].x << " " << instance.points[i].y;
        if (three)
            out << " " << instance.points[i].z;
        out << "\n";
    }
    out << "EOF\n";
    return out.str();
}

Tour parse_tour(const std::string &text) {
    Reader in(text);
    std::string line, value;
    while (in.line(line)) {
        const std::string key = keyword(line, value);
        if (key == "TYPE" && value != "TOUR")
            throw ParseError(in.number(), "the type is " + value + ", and a tour has TOUR");
        if (key != "TOUR_SECTION")
            continue;
        Tour tour;
        while (true) {
            const int city = in.whole(key);
            if (city == -1)
                return tour;
            if (city < 1)
                throw ParseError(in.number(), "a city is a number from 1 up, and -1 ends the tour");
            tour.push_back(city - 1);
        }
    }
    throw ParseError(std::max(in.number(), 1), "there is no TOUR_SECTION");
}

std::string format_tour(const Tour &tour, const std::string &name, const std::string &comment) {
    std::ostringstream out;
    out << "NAME : " << name << "\n";
    if (!comment.empty())
        out << "COMMENT : " << comment << "\n";
    out << "TYPE : TOUR\nDIMENSION : " << tour.size() << "\nTOUR_SECTION\n";
    for (const int city : tour)
        out << city + 1 << "\n";
    out << "-1\nEOF\n";
    return out.str();
}

std::int64_t check_tour(const Instance &instance, const Tour &tour) {
    const int n = instance.cities();
    if (static_cast<int>(tour.size()) != n)
        throw std::invalid_argument("the tour has " + std::to_string(tour.size()) +
                                    " cities, and the instance " + std::to_string(n));
    std::vector<bool> seen(n, false);
    std::int64_t length = 0;
    for (int i = 0; i < n; i++) {
        const int city = tour[i];
        if (city < 0 || city >= n)
            throw std::invalid_argument("city " + std::to_string(city + 1) + " is not from 1 to " +
                                        std::to_string(n));
        if (seen[city])
            throw std::invalid_argument("the tour visits city " + std::to_string(city + 1) + " twice");
        seen[city] = true;
        length += instance.distance(city, tour[(i + 1) % n]);
    }
    return length;
}
