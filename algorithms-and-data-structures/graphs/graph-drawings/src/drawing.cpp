#include "drawing.h"
#include <algorithm>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <ostream>
#include <stdexcept>

namespace {

struct VertexLook {
    const char *name, *fill, *line, *text;
    int width; // of the line around it
    bool dashed;
};
struct EdgeLook {
    const char *name, *colour;
    int width;
    bool dashed;
};

// The colours stay apart for people who do not tell red from green, and the lines differ too, for a drawing
// without colours. The order is that of the two enumerations.
const VertexLook VERTEX_LOOKS[] = {
    {"unseen", "#ffffff", "#8a8f98", "#222222", 1, false},
    {"waiting", "#fff0b8", "#8a6d00", "#222222", 2, true},
    {"current", "#f6b26b", "#222222", "#222222", 4, false},
    {"visited", "#bcd9f2", "#1f5f99", "#222222", 2, false},
    {"selected", "#1b6e53", "#0d3b2c", "#ffffff", 2, false},
};
const EdgeLook EDGE_LOOKS[] = {
    {"plain", "#8a8f98", 1, false}, {"waiting", "#b8860b", 2, true},  {"current", "#c4560a", 5, false},
    {"tree", "#1f5f99", 3, false},  {"rejected", "#9aa0a8", 1, true}, {"selected", "#1b6e53", 5, false},
};

const VertexLook &look(VertexStyle style) {
    return VERTEX_LOOKS[static_cast<int>(style)];
}
const EdgeLook &look(EdgeStyle style) {
    return EDGE_LOOKS[static_cast<int>(style)];
}

// The room that a text needs, in hundredths of an inch, in the fonts and sizes used below. It is an estimate
// on the safe side: the fonts of the machine are not known, and a capital W takes as much as two small
// letters.
std::size_t room(const std::string &text) {
    std::size_t sum = 0;
    for (unsigned char byte : text) {
        bool continues = (byte & 0xC0) == 0x80; // a character of UTF-8 that started before
        bool wide = byte >= 0x80 || byte == 'W' || byte == 'M' || byte == 'w' || byte == 'm' || byte == '@' ||
                    byte == '%';
        sum += continues ? 0 : wide ? 18 : byte >= 'A' && byte <= 'Z' ? 14 : 10;
    }
    return sum;
}

// A text for a comment: an SVG cannot have control characters, and a comment ends with the line.
std::string plain(std::string text) {
    for (char &byte : text)
        if (static_cast<unsigned char>(byte) < ' ' || byte == 0x7F)
            byte = '?';
    return text;
}

// A text for a label like <...>, which Graphviz reads as if it was HTML.
std::string html(const std::string &text) {
    std::string result;
    for (char byte : plain(text))
        result += byte == '&'   ? "&amp;"
                  : byte == '<' ? "&lt;"
                  : byte == '>' ? "&gt;"
                  : byte == '"' ? "&quot;"
                                : std::string(1, byte);
    return result;
}

// A text for a label like "...". There too Graphviz turns &amp; into &, and a backslash starts an escape.
std::string quoted(const std::string &text) {
    std::string result;
    for (char byte : plain(text))
        result += byte == '&' ? "&amp;" : byte == '"' ? "\\\"" : byte == '\\' ? "\\\\" : std::string(1, byte);
    return result;
}

// The note of a vertex. Without one the line has a space that does not break, as Graphviz would drop an empty
// line and the name would move.
std::string second_line(const std::string &note) {
    return note.empty() ? "\xC2\xA0" : quoted(note);
}

// Hundredths of an inch as inches, with a point whatever the language of the machine.
std::string inches(std::size_t hundredths) {
    std::string decimals = std::to_string(hundredths % 100);
    return std::to_string(hundredths / 100) + (decimals.size() == 1 ? ".0" : ".") + decimals;
}

// "Step 3 of 9: the caption"
std::string caption(const Sequence &sequence, std::size_t step) {
    return "Step " + std::to_string(step + 1) + " of " + std::to_string(sequence.steps.size()) + ": " +
           sequence.steps[step].caption;
}

// The title, the caption and the legend, as a table under the graph. It is as wide as the longest caption of
// the sequence, because the graph is centred on it and would move from one step to the next.
void write_legend(std::ostream &output, const Sequence &sequence, std::size_t step) {
    std::size_t longest = room(sequence.title);
    for (std::size_t other = 0; other < sequence.steps.size(); other++)
        longest = std::max(longest, room(caption(sequence, other)));
    const char *INNER =
        "<TR><TD><TABLE BORDER=\"0\" CELLBORDER=\"0\" CELLSPACING=\"6\" CELLPADDING=\"4\"><TR>";

    output << "  label=<<TABLE BORDER=\"0\" CELLBORDER=\"0\" CELLSPACING=\"0\">\n"
           << "    <TR><TD WIDTH=\"" << longest * 72 / 100 << "\"><B>" << html(sequence.title)
           << "</B></TD></TR>\n"
           << "    <TR><TD>" << html(caption(sequence, step)) << "</TD></TR>\n";
    if (!sequence.vertex_legend.empty()) {
        output << "    " << INNER;
        for (const auto &[style, meaning] : sequence.vertex_legend)
            output << "\n      <TD BORDER=\"" << look(style).width << "\" STYLE=\""
                   << (look(style).dashed ? "DASHED" : "SOLID") << "\" COLOR=\"" << look(style).line
                   << "\" BGCOLOR=\"" << look(style).fill << "\"><FONT COLOR=\"" << look(style).text << "\">"
                   << html(meaning) << "</FONT></TD>";
        output << "</TR></TABLE></TD></TR>\n";
    }
    if (!sequence.edge_legend.empty()) {
        output << "    " << INNER;
        for (const auto &[style, meaning] : sequence.edge_legend)
            output << "\n      <TD BORDER=\"" << look(style).width << "\" SIDES=\"B\" STYLE=\""
                   << (look(style).dashed ? "DASHED" : "SOLID") << "\" COLOR=\"" << look(style).colour
                   << "\">" << html(meaning) << "</TD>";
        output << "</TR></TABLE></TD></TR>\n";
    }
    output << "  </TABLE>>;\n";
}

// Whether a file is the page, or a drawing or an image of a step: frame-<three digits>.dot or .svg.
bool is_ours(const std::string &name) {
    const std::string start = "frame-";
    return name == "frames.html" ||
           (name.size() == start.size() + 7 && name.compare(0, start.size(), start) == 0 &&
            name.find_first_not_of("0123456789", start.size()) == start.size() + 3 &&
            (name.compare(start.size() + 3, 4, ".dot") == 0 ||
             name.compare(start.size() + 3, 4, ".svg") == 0));
}

} // namespace

std::string style_name(VertexStyle style) {
    return look(style).name;
}
std::string style_name(EdgeStyle style) {
    return look(style).name;
}

void write_dot(std::ostream &output, const Graph &graph, const Sequence &sequence, std::size_t step) {
    const Drawing &drawing = sequence.steps.at(step);
    std::size_t longest = 0;
    bool with_notes = false;
    for (int vertex = 0; vertex < graph.vertex_count(); vertex++)
        longest = std::max(longest, room(graph.name(vertex)));
    for (const Drawing &other : sequence.steps)
        for (const std::string &note : other.notes) {
            longest = std::max(longest, room(note));
            with_notes = with_notes || !note.empty();
        }

    output << "// " << plain(sequence.title) << "\n// " << plain(caption(sequence, step)) << '\n'
           << (graph.directed() ? "digraph" : "graph") << " {\n"
           << "  charset=\"UTF-8\"; bgcolor=\"white\"; labelloc=\"b\"; fontname=\"Arial\"; fontsize=13;\n"
           << "  node [shape=box, fixedsize=true, width=" << inches(longest + 40)
           << ", height=" << (with_notes ? "0.6" : "0.4") << ", fontname=\"Arial\", fontsize=13];\n"
           << "  edge [fontname=\"Arial\", fontsize=12];\n";

    for (int vertex = 0; vertex < graph.vertex_count(); vertex++) {
        const VertexLook &style = look(drawing.vertices.at(vertex));
        output << "  v" << vertex << " [id=\"v" << vertex << "\", class=\"" << style.name << "\", label=\""
               << quoted(graph.name(vertex))
               << (with_notes ? "\\n" + second_line(drawing.notes.at(vertex)) : "")
               << "\", style=\"rounded,filled" << (style.dashed ? ",dashed" : "") << "\", fillcolor=\""
               << style.fill << "\", color=\"" << style.line << "\", fontcolor=\"" << style.text
               << "\", penwidth=" << style.width << "];\n";
    }
    for (int number = 0; number < graph.edge_count(); number++) {
        const Edge &edge = graph.edges()[number];
        const EdgeLook &style = look(drawing.edges.at(number));
        output << "  v" << edge.from << (graph.directed() ? " -> " : " -- ") << "v" << edge.to << " [id=\"e"
               << number << "\", class=\"" << style.name << "\"";
        if (sequence.weights)
            output << ", label=\" " << edge.weight << " \"";
        output << ", color=\"" << style.colour << "\", penwidth=" << style.width;
        if (style.dashed)
            output << ", style=\"dashed\"";
        int head = drawing.heads.at(number);
        if (!graph.directed() && head != NO_HEAD)
            output << ", dir=\""
                   << (head == BOTH_HEADS ? "both"
                       : head == edge.to  ? "forward"
                                          : "back")
                   << "\"";
        output << "];\n";
    }
    write_legend(output, sequence, step);
    output << "}\n";
}

std::size_t write_frames(const std::string &folder, const Graph &graph, const Sequence &sequence) {
    namespace fs = std::filesystem;
    std::error_code error;
    fs::create_directories(folder, error);
    if (!fs::is_directory(folder, error))
        throw std::runtime_error("cannot create the folder " + folder + "; choose another one after --dot");

    std::vector<fs::path> earlier;
    for (const fs::directory_entry &entry : fs::directory_iterator(folder, error))
        if (is_ours(entry.path().filename().string()))
            earlier.push_back(entry.path());
    for (const fs::path &file : earlier)
        fs::remove(file, error);

    for (std::size_t step = 0; step < sequence.steps.size(); step++) {
        char name[32];
        std::snprintf(name, sizeof name, "frame-%03zu.dot", step);
        std::ofstream file(fs::path(folder) / name, std::ios::binary);
        write_dot(file, graph, sequence, step);
        file.close();
        if (!file)
            throw std::runtime_error("cannot write " + (fs::path(folder) / name).string());
    }
    return sequence.steps.size();
}
