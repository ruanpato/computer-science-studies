#include <stdio.h>
#include <stdlib.h>

typedef struct node {
    int info;                  // Information stored in the tree
    struct node *left, *right; // Next nodes
    int bf;                    // Balance factor
} node_t;

void update_all_bf(node_t *node);
node_t *insert(node_t *node, int);       // Inserts a node into the tree
node_t *remove_value(node_t *node, int); // Deletes a node from the tree
void pre_order(node_t *node);            // Shows the nodes in pre order
void in_order_bf(node_t *node);          //
void in_order(node_t *node);             // Shows the nodes in order
void post_order(node_t *node);           // Shows the nodes in post order
int height(node_t *node);                // Returns the height of the tree
node_t *rotate_right(node_t *node);      // Right rotation
node_t *rotate_left(node_t *node);       // Left rotation
node_t *rr_rotation(node_t *node);       // Right-Right rotation
node_t *ll_rotation(node_t *node);       // Left-Left rotation
node_t *lr_rotation(node_t *node);       // Left-Right rotation
node_t *rl_rotation(node_t *node);       // Right-Left rotation
int balance_factor(node_t *node);

int main() {
    node_t *root = NULL;
    int x, n, i, op;

    do {
        printf("\n1)Create");
        printf("\n2)Insert");
        printf("\n3)Delete");
        printf("\n4)Print");
        printf("\n5)Exit");
        printf("\n\nType your choice: ");
        scanf("%d", &op);

        switch (op) {
        case 1:
            printf("\nType the number of elements: ");
            scanf("%d", &n);
            printf("\nType the elements of the tree: ");
            while (root != NULL) {
                root = remove_value(root, root->info);
            }
            for (i = 0; i < n; i++) {
                scanf("%d", &x);
                root = insert(root, x);
            }
            update_all_bf(root);
            break;

        case 2:
            printf("\nType a value: ");
            scanf("%d", &x);
            root = insert(root, x);
            update_all_bf(root);
            break;

        case 3:
            printf("\nType a value:");
            scanf("%d", &x);
            root = remove_value(root, x);
            update_all_bf(root);
            break;

        case 4:
            printf("\nPre order sequence: ");
            pre_order(root);
            printf("\n\nIn order sequence: ");
            in_order(root);
            printf("\n\nPost order sequence: ");
            post_order(root);
            printf("\n");
            break;
        }
    } while (op != 5);

    while (root != NULL) {
        root = remove_value(root, root->info);
    }

    return 0;
}

void update_all_bf(node_t *node) { // update_all_bf - Balance Factor
    if (node != NULL) {
        node->bf = height(node);
        update_all_bf(node->left);
        node->bf = height(node);
        /*if(node->right != NULL && node->left != NULL)
            printf("(BF=%d)Node = %d, (BF=%d)Node->right = %d, (BF=%d)Node->left = %d\n", node->bf,
        node->info, node->right->bf, node->right->info, node->left->bf, node->left->info); else if(node->left
        != NULL) printf("(BF=%d)Node = %d, (BF=%d)Node->left = %d\n", node->bf, node->info, node->left->bf,
        node->left->info); else if(node->right != NULL) printf("(BF=%d)Node = %d, (BF=%d)Node->right = %d\n",
        node->bf, node->info, node->right->bf, node->right->info); else printf("(BF=%d)Node = %d\n", node->bf,
        node->info);*/
        update_all_bf(node->right);
    }
}

node_t *insert(node_t *T, int x) {
    if (T == NULL) {
        node_t *new_node = (node_t *)malloc(sizeof(node_t));
        new_node->info = x;
        new_node->left = NULL;
        new_node->right = NULL;
        new_node->bf = balance_factor(new_node);
        return new_node;
    } else if (x > T->info) { // insert into the right subtree
        T->right = insert(T->right, x);
        if (balance_factor(T) == -2) {
            if (x > T->right->info)
                T = rr_rotation(T);
            else
                T = rl_rotation(T);
        }
    } else if (x < T->info) {
        T->left = insert(T->left, x);
        if (balance_factor(T) == 2) {
            if (x < T->left->info)
                T = ll_rotation(T);
            else
                T = lr_rotation(T);
        }
    }

    T->bf = height(T);

    return (T);
}

node_t *remove_value(node_t *T, int x) {
    node_t *p;

    if (T == NULL) {
        return T;
        /*    if(x > T->info)
                T->right = remove_value(T-right, x);
            else if(x < T->info)
                T->left = remove_value(T->left, x);
            else{
                if(T->right == NULL && T->left == NULL){
                    free(T);
                    T = NULL;
                }else if(T->left != NULL && T->right == NULL){
                    node_t *aux = T->left;
                    T = T->left;
                    free(aux);
                }else if(T->right != NULL && T->left == NULL){
                    node_t *aux = T->right;
                    T = T->right;
                    free(aux);
                }else{
                    node_t *aux = smallest_node(T->right);
                    T->info = aux->info;
                    T->right = remove_value(T->right, aux->info);
                }
            }

            if(T==NULL)//{
                return T;*/
    } else if (x > T->info) { // Remove from the right subtree
        T->right = remove_value(T->right, x);
        if (balance_factor(T) == 2) {
            if (balance_factor(T->left) >= 0)
                T = ll_rotation(T);
            else
                T = lr_rotation(T);
        }
    } else if (x < T->info) {
        T->left = remove_value(T->left, x);
        if (balance_factor(T) == -2) { // Rebalance on the way back
            if (balance_factor(T->right) <= 0)
                T = rr_rotation(T);
            else
                T = rl_rotation(T);
        }
    } else {
        // The data to delete was found
        if (T->right != NULL) { // Remove its in-order successor
            p = T->right;
            // printf("\nPre order sequence: ");
            // pre_order(T);

            while (p->left != NULL)
                p = p->left;

            T->info = p->info;
            T->right = remove_value(T->right, p->info);

            if (balance_factor(T) == 2) { // Rebalance on the way back
                if (balance_factor(T->left) >= 0)
                    T = ll_rotation(T);
                else
                    T = lr_rotation(T);
            }
        } else {
            p = T->left;
            free(T);
            return (p);
        }
    }
    T->bf = height(T);
    return (T);
}

int height(node_t *node) {
    int left_height, right_height;
    if (node == NULL)
        return (0);

    if (node->left == NULL)
        left_height = 0;
    else
        left_height = 1 + node->left->bf;

    if (node->right == NULL)
        right_height = 0;
    else
        right_height = 1 + node->right->bf;

    if (left_height > right_height)
        return (left_height);

    return (right_height);
}

node_t *rotate_right(node_t *node) {
    node_t *aux0 = node->left, *aux1 = aux0->right;

    aux0->right = node;
    node->left = aux1;

    node->bf = balance_factor(node);
    aux0->bf = balance_factor(aux0);

    return aux0;
}

node_t *rotate_left(node_t *node) {
    node_t *aux2 = node->right, *aux3 = aux2->left;

    aux2->left = node;
    node->right = aux3;

    node->bf = balance_factor(node);
    aux2->bf = balance_factor(aux2);

    return aux2;
}

node_t *rr_rotation(node_t *node) {
    node = rotate_left(node);
    return (node);
}

node_t *ll_rotation(node_t *node) {
    node = rotate_right(node);
    return (node);
}

node_t *lr_rotation(node_t *node) {
    node->left = rotate_left(node->left);
    node = rotate_right(node);

    return (node);
}

node_t *rl_rotation(node_t *node) {
    node->right = rotate_right(node->right);
    node = rotate_left(node);
    return (node);
}

int balance_factor(node_t *node) { // balance_factor - Balance Factor
    int left_height, right_height; // left_height - left subtree | right_height - right subtree
    if (node == NULL)
        return (0);

    if (node->left == NULL)
        left_height = 0;
    else
        left_height = 1 + node->left->bf;

    if (node->right == NULL)
        right_height = 0;
    else
        right_height = 1 + node->right->bf;

    return (left_height - right_height);
}

// Prints the pre order walk
void pre_order(node_t *node) {
    if (node != NULL) {
        printf("%d(BF=%d)", node->info, balance_factor(node));
        pre_order(node->left);
        pre_order(node->right);
    }
}

// Prints the in order walk
void in_order(node_t *node) {
    if (node != NULL) {
        in_order(node->left);
        printf("%d(BF=%d)", node->info, balance_factor(node));
        in_order(node->right);
    }
}

void in_order_bf(node_t *node) {
    if (node != NULL) {
        in_order(node->left);
        node->bf = balance_factor(node);
        // printf("%d(BF=%d)", node->info, balance_factor(node));
        in_order(node->right);
    }
}

// Prints the post order walk
void post_order(node_t *node) {
    if (node != NULL) {
        post_order(node->left);
        post_order(node->right);
        printf("%d(BF=%d)", node->info, balance_factor(node));
    }
}
