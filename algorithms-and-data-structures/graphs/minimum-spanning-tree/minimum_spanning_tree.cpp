#include <algorithm>
#include <iostream>
#include <queue>
#include <string.h>
#include <vector>
#define MAX 11234
#define INF 2147483647 // Integer "ceil"
#define lli long long int

using namespace std;

int G[MAX][MAX], queue_aux[MAX], v, e, n, matrix_type,
    digit_count; // n == number_of_vertices, if matrix_type == 0 is adjacency, else is incidence
vector<pair<long long int, pair<int, int>>> edge_list; // (weight, two vertices) of the edge
class UnionFind {
  private:
    vector<int> parent, rank;

  public:
    UnionFind(int v) {
        rank.assign(v + 1, 0);
        parent.assign(v + 1, 0);
        for (int i = 0; i <= v; i++)
            parent[i] = i;
    }
    int find(int i) {
        while (i != parent[i])
            i = parent[i];
        return i;
    }
    bool is_same_set(int i, int j) {
        return find(i) == find(j);
    }
    void union_set(int i, int j) {
        if (is_same_set(i, j))
            return;
        int x = find(i), y = find(j);
        if (rank[x] > rank[y])
            parent[y] = x;
        else {
            parent[x] = y;
            if (rank[x] == rank[y])
                rank[y]++;
        }
    }
};

// =============== <Function Prototype Area> ============= //
// #                   Arguments: N/A                    # //
// #                    Returns: N/A                     # //
// #      Description: This function clears the console  # //
void clear();

// #            Arguments: An integer value              # //
// #    Returns: The number of digits of the argument    # //
// #    Description: This function counts the number of  # //
// #                         digits of an integer value  # //
int digits_of_integer(int x);

void kruskal();

// #                   Arguments: N/A                    # //
// #                    Returns: N/A                     # //
// #     Description: This function shows the matrix     # //
void show_matrix();

void prim(vector<vector<pair<int, int>>> &adj, int start);

void print_graph(vector<vector<pair<int, int>>> &adj);
void print_vertex_connection(vector<vector<pair<int, int>>> &adj, int vertex);

void add_edge(vector<vector<pair<int, int>>> &adj, int w, int u,
              int v); // Add an edge (from the adjacency matrix)

// ============== </Function Prototype Area> ============= //

int main() {
    digit_count = 0;
    do {
        cout << "1) Adjacency matrix." << endl
             << "2) Incidence matrix." << endl
             << "0) Finish execution." << endl
             << "> ";
        cin >> matrix_type;
        if (matrix_type == 0) {
            clear();
            cout << "Exiting." << endl;
            return 0;
        } else if (matrix_type == 1 || matrix_type == 2) {
            matrix_type = matrix_type == 1 ? 0 : 1;
            break;
        } else {
            clear();
            cout << "Invalid option." << endl;
        }
    } while (matrix_type != 0);

    cout << "Type the number of vertices: ";
    cin >> v;
    if (matrix_type == 1) { // In an incidence matrix the rows are vertices and the columns are edges
        cout << "Type the number of edges: ";
        cin >> e;
    } else { // In an adjacency matrix the rows and the columns are vertices
        e = v;
    }
    vector<int> incidence(e);
    for (int i = 0; i < e; i++)
        incidence[i] = -1;
    vector<vector<pair<int, int>>> adj(v);

    // Read position by position
    for (int i = 0; i < v; i++) {     // Row (vertex) of the matrix
        for (int j = 0; j < e; j++) { // Column (vertex or edge) of the matrix
            cout << "  G[" << i << "][" << j << "]: ";
            cin >> G[i][j];
            if (G[i][j] == 0)  // Needed for the implementations to work
                G[i][j] = INF; // Means it is unreachable
        }
    }
    // Turn the matrix (incidence or adjacency) into adjacency lists
    for (int i = 0; i < v; i++)         // Row (vertex) of the matrix
        for (int j = 0; j < e; j++)     // Column (vertex or edge) of the matrix
            if (G[i][j] != INF) {       // If there is a connection
                if (matrix_type == 0) { // Adjacency matrix
                    add_edge(adj, G[i][j], i, j);
                    G[j][i] = INF;
                } else if (matrix_type == 1) { // Incidence Matrix
                    if (incidence[j] == -1) {
                        incidence[j] = i; // Edge j keeps its first vertex
                    } else {
                        add_edge(adj, G[i][j], incidence[j], i);
                    }
                }
            }
    clear();
    int start, op;
    do {
        cout << "1. Print all graph.\n2. Prim.\n3. Kruskal.\n4. Print all edges.\n5. Print a vertex and its "
                "adjacent vertices.\n0. Exit\n->";
        cin >> op;
        switch (op) {
        case 0:
            clear();
            cout << "Exiting.\n";
            return 0;
            break;
        case 1:
            print_graph(adj);
            break;
        case 2:
            cout << "Type the initial vertex.\n-> ";
            cin >> start;
            if (!(start < 0) && start < v)
                prim(adj, start);
            else
                cout << "Invalid vertex value.\n";
            break;
        case 3:
            kruskal();
            break;
        case 4:
            cout << " Edge   Weight\n";
            for (auto x : edge_list) {
                cout << "[" << x.second.first << "-" << x.second.second << "] (" << x.first << ")\n";
            }
            break;
        case 5:
            clear();
            cout << "Type the vertex number.\n->";
            cin >> start;
            if (!(start < 0) && start < v)
                print_vertex_connection(adj, start);
            else
                cout << "Invalid vertex value.\n";
            break;
        default:
            clear();
            cout << "Invalid option.\n";
            break;
        }
    } while (op != 0);

    return 0;
}

// Undirected graph
void add_edge(vector<vector<pair<int, int>>> &adj, int w, int u,
              int v) { // Add an edge (from the adjacency matrix)
    adj[u].push_back(make_pair(v, w));
    adj[v].push_back(make_pair(u, w));
    edge_list.push_back(make_pair((long long int)w, make_pair(u, v)));
}

// #                   Arguments: N/A                    # //
// #                    Returns: N/A                     # //
// #      Description: This function clears the console  # //
void clear() {
    // CSI[2J clears screen, CSI[H moves the cursor to top-left corner
    std::cout << "\x1B[2J\x1B[H";
}

void kruskal() {
    long long int cost = 0;
    UnionFind uf(v); // vertex
    pair<long long int, pair<int, int>> edge;
    sort(edge_list.begin(), edge_list.end());

    cout << "  Edge     Weight      \n";
    for (size_t i = 0; i < edge_list.size(); i++) { // edges
        edge = edge_list[i];
        if (!uf.is_same_set(edge.second.first, edge.second.second)) {
            cost += edge.first;
            cout << edge.second.first << " - " << edge.second.second << "    " << edge.first << '\n';
            uf.union_set(edge.second.first, edge.second.second);
        }
    }
    cout << "Cost = " << cost << "\n";
}

void print_graph(vector<vector<pair<int, int>>> &adj) {
    for (int i = 0; i < v; ++i) {
        // cout << "i= " << adj[i].size() << "\n";
        cout << "[" << i << "] - { ";
        for (auto x : adj[i]) {
            cout << "[" << x.first << "](" << x.second << ") ";
        }
        printf("}\n");
    }
}

void print_vertex_connection(vector<vector<pair<int, int>>> &adj, int vertex) {
    cout << "Vertex: [" << vertex << "] - {";
    for (auto x : adj[vertex])
        cout << x.first << "(" << x.second << "), ";
    printf("}\n");
}

void prim(vector<vector<pair<int, int>>> &adj, int start) {
    vector<bool> in_mst(v, false); // Set all values of the vector to false
    in_mst[start] = true;          // Change the first value of in_mst to true (in this way including in mst)

    priority_queue<pair<int, pair<int, int>>> pq; // weight, vertex, parent
    pair<int, pair<int, int>> vertex, front;
    int u, w, o;

    long long int cost = 0;
    // Put in PQ the adjacency vertex
    for (auto x : adj[start]) {
        pq.push(make_pair(
            -x.second,
            make_pair(-x.first,
                      start))); // w first to order pq by weight, u is destination, and last is origin
    }
    cout << "  Edge     Weight      \n";
    while (!pq.empty()) {
        front = pq.top();
        pq.pop();
        u = -front.second.first;
        w = -front.first;
        o = front.second.second;

        if (!in_mst[u] && in_mst[o]) {
            cost += (long long int)w;
            in_mst[u] = true;
            cout << o << " - " << u << "    " << w << '\n';
            for (auto x : adj[u]) {
                if (!in_mst[x.first])
                    pq.push(make_pair(-x.second, make_pair(-x.first, u)));
            }
        }
    }
    cout << "Cost: " << cost << "\n";
}
