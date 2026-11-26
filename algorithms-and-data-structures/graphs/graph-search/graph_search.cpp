#include <iostream>
#include <queue>
#include <stdio.h>
#include <string.h>
#include <vector>
#define MAX 11234

using namespace std;

priority_queue<int, std::vector<int>, std::greater<int>> pq;
bool visited[MAX];
int queue_begin, queue_end;
int G[MAX][MAX], queue_aux[MAX], v, e, n,
    matrix_type; // n == number_of_vertices, if matrix_type == 0 is adjacency, else is incidence
void breadth_first_search(int start, int end);
void depth_first_search(int start, int end);
bool adjacent(int i, int j);
int dequeue();
void enqueue(int i);
void clear();

int main() {
    int op, i, j;
    char a = 'a';
    memset(visited, 0, MAX);

    do {
        cout << "1) Adjacency matrix." << endl
             << "2) Incidence matrix." << endl
             << "0) Finish execution." << endl
             << "> ";
        cin >> op;
        if (op == 0) {
            clear();
            cout << "Exiting." << endl;
            return 0;
        } else if (op == 1 || op == 2) {
            matrix_type = op == 1 ? 0 : 1;
            break;
        } else {
            clear();
            cout << "Invalid option." << endl;
        }
    } while (op != 0);

    cout << "Type the number of vertices: ";
    cin >> v;
    if (op == 2) {
        cout << "Type the number of edges: ";
        cin >> e;
    } else {
        e = v;
    }
    cout << "  ";
    if (matrix_type == 1)
        for (i = 0; i < e; i++)
            cout << a++ << " ";
    else
        for (i = 0; i < e; i++)
            cout << i + 1 << " ";
    cout << endl;

    for (i = 0; i < v; i++) {
        cout << i + 1 << " ";
        for (j = 0; j < e; j++) {
            cin >> G[i][j];
        }
    }
    do {
        cout << "To exit, type -1 as the start and destination vertices" << endl << "Type the start vertex: ";
        cin >> i;
        cout << "Type the destination vertex: ";
        cin >> j;
        if (i != -1 && j != -1) {
            while (!pq.empty())
                pq.pop();
            cout << "Depth-first search:" << endl;
            depth_first_search(i, j);
            memset(visited, 0, MAX);
            while (!pq.empty())
                pq.pop();
            cout << endl << "Breadth-first search:" << endl;
            breadth_first_search(i, j);
            memset(visited, 0, MAX);
        }
    } while (i != -1 && j != -1);

    return 0;
}

void clear() {
    // CSI[2J clears screen, CSI[H moves the cursor to top-left corner
    std::cout << "\x1B[2J\x1B[H";
}

// Whether vertices i and j share an edge, in either kind of matrix
bool adjacent(int i, int j) {
    if (matrix_type == 0)
        return G[i][j] == 1;
    for (int k = 0; k < e; k++)
        if (i != j && G[i][k] && G[j][k])
            return true;
    return false;
}

void breadth_first_search(int start, int end) {
    int i, j;
    memset(visited, false, MAX);

    queue_begin = 0;
    queue_end = 0;

    for (i = 0; i < MAX; i++)
        visited[i] = 0;

    visited[start] = 1;

    // Print the current node
    cout << "Current node: " << start << "\nFrontier: {";

    // enqueue visited vertex
    enqueue(start);

    // continue till queue is not empty
    while (queue_begin <= queue_end) {
        // dequeue first element from the queue
        i = dequeue();

        for (j = 0; j < v; j++) {
            if (visited[j] == 0 && adjacent(i, j)) {
                // mark vertex as visited
                visited[j] = 1;
                if (j == end)
                    printf("(%d), ", j);
                else
                    printf("%d, ", j);
                // push vertex into the queue
                enqueue(j);
            }
        }
    }
    printf("}.\n");
}

void enqueue(int i) {
    queue_aux[queue_end] = i;
    queue_end++;
}

int dequeue() {
    int index = queue_begin;
    queue_begin++;
    return queue_aux[index];
}

void depth_first_search(int start, int end) {
    int j, i;

    visited[start] = true;

    if (matrix_type == 0) {
        if (start == end) {
            printf("(%d), ", start);
        } else {
            printf("%d, ", start);
        }

        for (i = 0; i < v; i++)
            if (!visited[i] && G[start][i] == 1) {
                depth_first_search(i, end);
            }
    } else {
        if (start == end) {
            printf("(%d), ", start);
        } else {
            printf("%d, ", start);
        }

        for (i = 0; i < e; i++) {
            if (G[start][i]) {
                for (j = 0; j < v; j++)
                    if (G[j][i] && j != start) {
                        pq.push(j);
                    }
            }
        }
        while (!pq.empty()) {
            if (visited[pq.top()]) {
                pq.pop();
            } else if (!visited[pq.top()])
                depth_first_search(pq.top(), end);
        }
    }
}