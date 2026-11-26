#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

//<#### Appearence defines ####>//
#define CB_DEF "\x1b[49m"    // Default background color
#define CB_BLA "\x1b[40m"    // Black background color
#define CB_RED "\x1b[41m"    // Red background color
#define CB_GRE "\x1b[42m"    // Green background color
#define CB_YEL "\x1b[43m"    // Yellow background color
#define CB_BLU "\x1b[44m"    // Blue background color
#define CB_MAG "\x1b[45m"    // Magenta background color
#define CB_CYA "\x1b[46m"    // Cyan background color
#define CB_WHI "\x1b[47m"    // White background color
#define CB_lGRY "\x1b[100m"  // Light Grey background color
#define CB_lRED "\x1b[101m"  // Light Red background color
#define CB_lGRE "\x1b[102m"  // Light Green background color
#define CB_lYEL "\x1b[103m"  // Light Yellow background color
#define CB_lBLU "\x1b[104m"  // Light Blue background color
#define CB_lMAG "\x1b[105m"  // Light Magenta background color
#define CB_lCYA "\x1b[106m"  // Light Cyan background color
#define CB_lWHI "\x1b[107m"  // Light White background color
#define C_BOLDon "\x1b[1m"   // Bold font on
#define C_BOLDoff "\x1b[21m" // Bold font off
#define C_DEF "\x1b[0m"      // Default font color
#define C_BLA "\x1b[30m"     // Black font color
#define C_RED "\x1b[31m"     // Red font color
#define C_GRE "\x1b[32m"     // Green font color
#define C_YEL "\x1b[33m"     // Yellow font color
#define C_BLU "\x1b[34m"     // Blue font color
#define C_MAG "\x1b[35m"     // Magenta font color
#define C_CYA "\x1b[36m"     // Cyan font color
#define C_WHI "\x1b[37m"     // White font color
#define C_lGRY "\x1b[90m"    // Light Grey font color
#define C_lRED "\x1b[91m"    // Light Red font color
#define C_lGRE "\x1b[92m"    // Light Green font color
#define C_lYEL "\x1b[93m"    // Light Yellow font color
#define C_lBLU "\x1b[94m"    // Light Blue font color
#define C_lMAG "\x1b[95m"    // Light Magenta font color
#define C_lCYA "\x1b[96m"    // Light Cyan font color
#define C_lWHI "\x1b[97m"    // Light White font color
//</#### Appearence defines ####>//

typedef struct tree_node {
    int info;
    struct tree_node *left;
    struct tree_node *right;
} node_t;

// A function that walks the Binary Search Tree in order
void in_order(node_t *root);
// Print the tree in "2D" [Not implemented yet]

// Print the tree with parentheses(Like a Venn diagram) [Not implemented yet]

// Function that starts the tree
void init_tree(node_t **root);
// A function that inserts a new node with a given key (info) into the Binary Search Tree
node_t *insert(node_t *node, int info);
// A function that tries to insert N nodes with pseudo-random keys(info) into the Binary Search Tree
void insert_random(node_t **node);
// A function that clears the screen when called
void clear_screen();
// A function that creates a new node of the Binary Search Tree.
node_t *new_node(int item);
// Pre order.
void pre_order(node_t *node);
// Post order.
void post_order(node_t *node);
// Removes the given node if it finds it.
void remove_node(node_t **root, int number);
// Function that returns the "largest element of the tree (that is, the rightmost one).
node_t *largest_node(node_t **node);
// Function that returns the smallest element of the tree (that is, the leftmost one).
node_t *smallest_node(node_t **node);

int main() {
    int option, value, opt;
    node_t *root = NULL;
    clear_screen();
    do {
        printf(C_RED C_BOLDon "[1]" C_DEF C_WHI " Insert into the tree.\n" C_RED C_BOLDon "[2]" C_DEF C_WHI
                              " Remove from the tree.\n" C_RED C_BOLDon "[3]" C_DEF C_WHI
                              " Fill the BST (at random).\n" C_RED C_BOLDon "[4]" C_DEF C_WHI
                              " Show in order.\n" C_RED C_BOLDon "[5]" C_DEF C_WHI
                              " Show in pre order.\n" C_RED C_BOLDon "[6]" C_DEF C_WHI
                              " Show in post order.\n" C_RED C_BOLDon "[0]" C_DEF C_WHI
                              " End the program.\n" C_BLU C_BOLDon "-> " C_DEF);
        scanf("%d", &option);
        if (option == 1) {
            clear_screen();
            printf(C_lGRE C_BOLDon "[?] Type the value to insert into the tree.\n" C_BLU "-> " C_DEF);
            scanf("%d", &value);
            root = insert(root, value);
        } else if (option == 2) {
            clear_screen();
            printf(C_RED C_BOLDon "[?] Type the value to remove from the tree\n" C_BLU "-> " C_DEF);
            scanf("%d", &opt);
            remove_node(&root, opt);
        } else if (option == 3) {
            clear_screen();
            insert_random(&root);
        } else if (option == 4) {
            clear_screen();
            if (root != NULL) {
                printf(C_MAG C_BOLDon "[*] In order: [ " C_DEF);
                in_order(root);
                printf(C_MAG C_BOLDon "]\n" C_DEF);
            } else {
                printf(C_RED C_BOLDon "[!] The tree is empty!\n" C_DEF);
            }
        } else if (option == 5) {
            clear_screen();
            if (root != NULL) {
                printf(C_MAG C_BOLDon "[*] Pre order: [ " C_DEF);
                pre_order(root);
                printf(C_MAG C_BOLDon "]\n" C_DEF);
            } else {
                printf(C_RED C_BOLDon "[!] The tree is empty!\n" C_DEF);
            }
        } else if (option == 6) {
            clear_screen();
            if (root != NULL) {
                printf(C_MAG C_BOLDon "[*] Post order: [ " C_DEF);
                post_order(root);
                printf(C_MAG C_BOLDon "]\n" C_DEF);
            } else {
                printf(C_RED C_BOLDon "[!]The tree is empty!\n" C_DEF);
            }
        } else if (option == 0) {
            clear_screen();
            printf(C_RED C_BOLDon "[*] Program ended.\n" C_DEF);
        } else {
            clear_screen();
            printf(C_RED C_BOLDon "[!] Invalid option.\n" C_DEF);
        }
    } while (option != 0);

    while (root != NULL) {
        remove_node(&root, root->info);
    }

    return 0;
}

// A function that walks the Binary Search Tree in order
void in_order(node_t *root) {
    if (root != NULL) {
        in_order(root->left);
        printf(C_MAG C_BOLDon "%d " C_DEF, root->info);
        in_order(root->right);
    }
}

// Function that starts the tree
void init_tree(node_t **root) {
    *root = NULL;
}

// A function that inserts a new node with a given key (info) into the Binary Search Tree
node_t *insert(node_t *node, int info) {
    // If the tree is empty, return a new node
    if (node == NULL)
        return new_node(info);

    // Otherwise, go down the tree
    if (info < node->info)
        node->left = insert(node->left, info);
    else if (info > node->info)
        node->right = insert(node->right, info);

    // returns the pointer of the node (unchanged)
    return node;
}

// A function that tries to insert N nodes with pseudo-random keys(info) into the Binary Search Tree
void insert_random(node_t **node) {
    int i, siz;
    srand(time(NULL));
    clear_screen();
    printf(C_RED
           "[?]" C_DEF C_WHI
           " Type how many numbers to generate at random(for 100 type a value <= 0)\n" C_DEF C_BLU C_BOLDon
           "-> " C_BOLDoff C_DEF);
    scanf("%d", &siz);
    siz = siz <= 0 ? 100 : siz;
    for (i = 0; i < siz; i++)
        *node = insert(*node, (rand() % 1000));
}

// A function that clears the screen when called
void clear_screen() {
    const char *term = getenv("TERM");
    if (term == NULL || strcmp(term, "dumb") != 0) {
        printf("\033[H\033[2J");
    }
}

// Function that returns the "largest element of the tree (that is, the rightmost one)
node_t *largest_node(node_t **node) {
    if ((*node)->right != NULL) {
        return largest_node(&(*node)->right);
    } else {
        node_t *aux = *node;
        if ((*node)->left != NULL) {
            *node = (*node)->left;
        } else {
            *node = NULL;
        }
        return aux;
    }
}

// Function that returns the smallest element of the tree (that is, the leftmost one)
node_t *smallest_node(node_t **node) {
    if ((*node)->left != NULL) {
        return smallest_node(&(*node)->left);
    } else {
        node_t *aux = *node;
        if ((*node)->right != NULL) {
            *node = (*node)->right;
        } else {
            *node = NULL;
        }
        return aux;
    }
}

// A function that creates a new node of the Binary Search Tree
node_t *new_node(int item) {
    node_t *temp = (node_t *)malloc(sizeof(node_t));
    temp->info = item;
    temp->left = temp->right = NULL;
    return temp;
}

// Pre order
void pre_order(node_t *node) {
    if (node != NULL) {
        printf(C_MAG C_BOLDon "%d " C_DEF, node->info);
        pre_order(node->left);
        pre_order(node->right);
    }
}

// Post order
void post_order(node_t *node) {
    if (node != NULL) {
        post_order(node->left);
        post_order(node->right);
        printf(C_MAG C_BOLDon "%d " C_DEF, node->info);
    }
}

// Removes the given node if it finds it.
void remove_node(node_t **root, int info) {
    if (*root == NULL) {
        clear_screen();
        printf(C_RED C_BOLDon "[!] Value not found in the tree!\n" C_DEF);
        return;
    }
    if (info < (*root)->info)
        remove_node(&(*root)->left, info);
    else {
        if (info > (*root)->info)
            remove_node(&(*root)->right, info);
        else {
            node_t *to_remove = *root;
            if (((*root)->left == NULL) && ((*root)->right == NULL)) {
                free(to_remove);
                (*root) = NULL;
            } else {
                if ((*root)->left == NULL) {
                    (*root) = (*root)->right;
                    to_remove->right = NULL;
                    free(to_remove);
                    to_remove = NULL;
                } else {
                    if ((*root)->right == NULL) {
                        (*root) = (*root)->left;
                        to_remove->left = NULL;
                        free(to_remove);
                        to_remove = NULL;
                    } else {
                        to_remove = largest_node(&(*root)->left);
                        to_remove->left =
                            (*root)->left; // to_remove = smallest_node(&(*root)->right); //Would also work
                        to_remove->right = (*root)->right;
                        (*root)->left = (*root)->right = NULL;
                        free((*root));
                        *root = to_remove;
                        to_remove = NULL;
                    }
                }
            }
        }
    }
}