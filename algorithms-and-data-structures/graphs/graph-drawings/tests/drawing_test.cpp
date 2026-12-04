#include "drawing.h"
#include "tests.h"
#include <filesystem>
#include <fstream>

namespace {

namespace fs = std::filesystem;

Sequence one_step(const Graph &graph) {
    Sequence sequence;
    sequence.title = "A title";
    sequence.steps.push_back(
        {"a caption", std::vector<VertexStyle>(graph.vertex_count(), VertexStyle::unseen),
         std::vector<EdgeStyle>(graph.edge_count(), EdgeStyle::plain),
         std::vector<std::string>(graph.vertex_count()), std::vector<int>(graph.edge_count(), -1)});
    return sequence;
}

std::string dot_of(const Graph &graph, const Sequence &sequence, std::size_t step = 0) {
    std::ostringstream output;
    write_dot(output, graph, sequence, step);
    return output.str();
}

bool has(const std::string &text, const std::string &part) {
    return text.find(part) != std::string::npos;
}

void test_styles() {
    Graph graph = graph_of("undirected\nedge a b 7\nedge b a 8\n");
    Sequence sequence = one_step(graph);
    sequence.weights = true;
    sequence.steps[0].vertices[1] = VertexStyle::visited;
    sequence.steps[0].edges[0] = EdgeStyle::tree;
    sequence.steps[0].heads = {0, -1};
    sequence.vertex_legend = {{VertexStyle::visited, "seen & done"}};
    std::string text = dot_of(graph, sequence);
    CHECK(text.rfind("// A title\n// Step 1 of 1: a caption\ngraph {\n", 0) == 0);
    CHECK(has(text, "v0 [id=\"v0\", class=\"unseen\", label=\"a\""));
    CHECK(has(text, "v1 [id=\"v1\", class=\"visited\", label=\"b\""));
    CHECK(has(text, "v0 -- v1 [id=\"e0\", class=\"tree\", label=\" 7 \""));
    CHECK(has(text, "dir=\"back\"")); // the edge was followed from b to a
    CHECK(has(text, "v1 -- v0 [id=\"e1\", class=\"plain\", label=\" 8 \""));
    CHECK(has(text, "seen &amp; done"));

    Graph directed = graph_of("directed\nedge a b 7\n");
    text = dot_of(directed, one_step(directed));
    CHECK(has(text, "\ndigraph {\n"));
    CHECK(has(text, "v0 -> v1 [id=\"e0\", class=\"plain\", color"));
    CHECK(!has(text, "dir="));
}

// A note of one step leaves room for it in all of them, so nothing moves from one to the next.
void test_same_size() {
    Graph graph = graph_of("undirected\nedge a b\n");
    Sequence sequence = one_step(graph);
    std::string alone = dot_of(graph, sequence);
    sequence.steps.push_back(sequence.steps[0]);
    sequence.steps[1].notes[0] = "a note";
    auto size = [](const std::string &text) { return text.substr(text.find("width="), 25); };
    CHECK(size(dot_of(graph, sequence, 0)) == size(dot_of(graph, sequence, 1)));
    CHECK(size(dot_of(graph, sequence, 0)) != size(alone));
    CHECK(has(dot_of(graph, sequence, 0), "label=\"a\\n\xC2\xA0\""));
    CHECK(has(dot_of(graph, sequence, 1), "label=\"a\\na note\""));
    std::string before = size(dot_of(graph, sequence, 0));
    sequence.steps[1].notes[0] = "a note that is longer than the name";
    CHECK(size(dot_of(graph, sequence, 0)) != before); // it had the height of two lines, so this is the width
    CHECK(size(dot_of(graph, sequence, 0)) == size(dot_of(graph, sequence, 1)));
}

// The characters that mean something in DOT are written so that they mean themselves.
void test_names() {
    Graph graph(false);
    graph.add_vertex("say\"hi\"");
    graph.add_vertex("back\\nslash");
    graph.add_vertex("&amp;");
    graph.add_vertex("bell\a");
    Sequence sequence = one_step(graph);
    sequence.title = "<b>\"&\"\n";
    std::string text = dot_of(graph, sequence);
    CHECK(has(text, "label=\"say\\\"hi\\\"\""));
    CHECK(has(text, "label=\"back\\\\nslash\""));
    CHECK(has(text, "label=\"&amp;amp;\""));
    CHECK(has(text, "label=\"bell?\""));
    CHECK(has(text, "<B>&lt;b&gt;&quot;&amp;&quot;?</B>"));
    CHECK(text.rfind("// <b>\"&\"?\n", 0) == 0);
}

// Writing again into a folder takes the drawings of the run before away, and nothing else.
void test_frames() {
    const fs::path folder = "build/test-frames/new";
    fs::remove_all(folder.parent_path());
    Graph graph = graph_of("undirected\nedge a b\n");
    Sequence sequence = one_step(graph);
    sequence.steps.resize(3, sequence.steps[0]);
    CHECK(write_frames(folder.string(), graph, sequence) == 3);
    for (const char *name : {"frame-002.svg", "frames.html", "frame-2.dot", "my-frame-002.dot", "notes.txt"})
        std::ofstream(folder / name) << "x";
    sequence.steps.resize(2);
    CHECK(write_frames(folder.string(), graph, sequence) == 2);
    for (const char *gone : {"frame-002.dot", "frame-002.svg", "frames.html"})
        CHECK(!fs::exists(folder / gone));
    for (const char *kept :
         {"frame-000.dot", "frame-001.dot", "frame-2.dot", "my-frame-002.dot", "notes.txt"})
        CHECK(fs::exists(folder / kept));
    CHECK(
        throws<std::runtime_error>([&] { write_frames((folder / "notes.txt").string(), graph, sequence); }));
    CHECK(throws<std::runtime_error>(
        [&] { write_frames((folder / "notes.txt/x").string(), graph, sequence); }));
    fs::create_directory(folder / "full");
    fs::create_directory(folder / "full/frame-000.dot"); // in the way of the file
    std::ofstream(folder / "full/frame-000.dot/x") << "x";
    CHECK(throws<std::runtime_error>([&] { write_frames((folder / "full").string(), graph, sequence); }));
    fs::remove_all(folder.parent_path());
}

} // namespace

void test_drawing() {
    test_styles();
    test_same_size();
    test_names();
    test_frames();
}
