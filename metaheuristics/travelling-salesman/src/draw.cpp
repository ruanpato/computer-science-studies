#include "draw.hpp"

#include <algorithm>
#include <cmath>
#include <sstream>

namespace {

// Puts the cities of an instance in a box of the given width, with the north up, and sets its height.
std::vector<Point> fit(const Instance &instance, double width, double &height) {
    std::vector<Point> points = instance.map();
    if (instance.weight_type == "GEO" && instance.display.empty()) {
        for (Point &p : points)
            std::swap(p.x, p.y); // the latitude comes first in the file
    }
    double left = points[0].x, right = left, bottom = points[0].y, top = bottom;
    for (const Point &p : points) {
        left = std::min(left, p.x);
        right = std::max(right, p.x);
        bottom = std::min(bottom, p.y);
        top = std::max(top, p.y);
    }
    const double side = std::max({right - left, top - bottom, 1e-9});
    // A tall map is made narrower, so that the box is never higher than wide.
    const double scale = width / side;
    height = (top - bottom) * scale;
    for (Point &p : points)
        p = {(p.x - left) * scale, (top - p.y) * scale, 0};
    return points;
}

std::string utf8(int code) {
    std::string out;
    out += static_cast<char>(0xe0 | code >> 12);
    out += static_cast<char>(0x80 | (code >> 6 & 0x3f));
    out += static_cast<char>(0x80 | (code & 0x3f));
    return out;
}

std::string escape(const std::string &text) {
    std::string out;
    for (const char c : text) {
        if (c == '&')
            out += "&amp;";
        else if (c == '<')
            out += "&lt;";
        else
            out += c;
    }
    return out;
}

} // namespace

std::string draw_map(const Instance &instance, const Tour &tour, int width) {
    if (instance.map().empty())
        return "";
    // A Braille character has two columns and four rows of dots.
    double height = 0;
    const std::vector<Point> points = fit(instance, 2 * width - 1, height);
    const int columns = 2 * width, rows = (static_cast<int>(height) / 4 + 1) * 4;
    std::vector<bool> dots(static_cast<std::size_t>(columns) * rows, false);
    const auto at = [&](double x, double y) {
        const int column = std::clamp(static_cast<int>(std::lround(x)), 0, columns - 1);
        const int row = std::clamp(static_cast<int>(std::lround(y)), 0, rows - 1);
        dots[static_cast<std::size_t>(row) * columns + column] = true;
    };
    for (std::size_t i = 0; i < tour.size(); i++) {
        const Point &a = points[tour[i]], &b = points[tour[(i + 1) % tour.size()]];
        const int steps = static_cast<int>(std::ceil(std::max(std::abs(a.x - b.x), std::abs(a.y - b.y)))) + 1;
        for (int s = 0; s <= steps; s++)
            at(a.x + (b.x - a.x) * s / steps, a.y + (b.y - a.y) * s / steps);
    }
    static const int bits[4][2] = {{0x01, 0x08}, {0x02, 0x10}, {0x04, 0x20}, {0x40, 0x80}};
    std::string out;
    for (int row = 0; row < rows; row += 4) {
        std::string line;
        std::size_t used = 0;
        for (int column = 0; column < columns; column += 2) {
            int code = 0;
            for (int r = 0; r < 4; r++) {
                for (int c = 0; c < 2; c++) {
                    if (dots[static_cast<std::size_t>(row + r) * columns + column + c])
                        code |= bits[r][c];
                }
            }
            line += code == 0 ? " " : utf8(0x2800 + code);
            if (code != 0)
                used = line.size();
        }
        out += line.substr(0, used) + "\n";
    }
    return out;
}

std::string draw_curve(const Result &result, std::int64_t reads, int width) {
    if (result.log.empty())
        return "";
    const double last = static_cast<double>(result.cost);
    double first = 0;
    std::string out;
    for (int i = 1; i <= width; i++) {
        const std::int64_t cost = result.cost_after(reads / width * i + reads % width * i / width);
        if (cost < 0) {
            out += " ";
            continue;
        }
        if (first == 0)
            first = std::max(static_cast<double>(cost), last + 1);
        // On a logarithmic scale, since the last improvements are the small ones.
        const double part = std::log1p(static_cast<double>(cost) - last) / std::log1p(first - last);
        out += utf8(0x2581 + std::clamp(static_cast<int>(std::ceil(part * 7)), 0, 7));
    }
    return out;
}

std::string draw_svg(const Instance &instance, const Tour &tour, const std::string &title) {
    if (instance.map().empty())
        throw std::invalid_argument("this instance has no coordinates, and so no map");
    const double side = 760, margin = 20;
    double height = 0;
    const std::vector<Point> points = fit(instance, side, height);
    std::ostringstream out;
    out.precision(6);
    out << "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 " << side + 2 * margin << " "
        << height + 2 * margin + 24 << "\" font-family=\"sans-serif\">\n";
    out << "<title>" << escape(title) << "</title>\n";
    out << "<rect width=\"100%\" height=\"100%\" fill=\"#ffffff\"/>\n";
    out << "<text x=\"" << margin << "\" y=\"22\" font-size=\"14\" fill=\"#333333\">" << escape(title)
        << "</text>\n";
    out << "<g transform=\"translate(" << margin << " " << margin + 16 << ")\">\n<polygon points=\"";
    for (const int city : tour)
        out << points[city].x << "," << points[city].y << " ";
    out << "\" fill=\"none\" stroke=\"#2a6f97\" stroke-width=\"2\" stroke-linejoin=\"round\"/>\n";
    for (const Point &p : points)
        out << "<circle cx=\"" << p.x << "\" cy=\"" << p.y << "\" r=\"3\" fill=\"#c8553d\"/>\n";
    out << "</g>\n</svg>\n";
    return out.str();
}
