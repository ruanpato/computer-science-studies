// Changes a recipe to another number of servings in two ways: a function that receives a copy of the record
// and returns the changed copy, and a function that receives its address and changes the record itself.
#include "../input.h"

struct recipe {
    char name[31];
    long servings;
    double flour_grams;
    double sugar_grams;
    double eggs;
};

bool read_recipe(struct recipe *recipe);
struct recipe scaled(struct recipe recipe, long servings);
void scale(struct recipe *recipe, long servings);
void print_recipe(const char *title, const struct recipe *recipe);

int main(void) {
    struct recipe recipe;
    long guests;
    if (!read_recipe(&recipe) || !read_number("How many guests are coming?", 1, 1000, &guests))
        return 1;
    struct recipe for_the_party = scaled(recipe, guests);
    print_recipe("What scaled() returned", &for_the_party);
    print_recipe("The recipe after scaled()", &recipe);
    scale(&recipe, guests);
    print_recipe("The recipe after scale()", &recipe);
    return 0;
}

bool read_recipe(struct recipe *recipe) {
    long flour, sugar, eggs;
    if (!read_text("Name of the recipe:", recipe->name, sizeof recipe->name) ||
        !read_number("Servings:", 1, 1000, &recipe->servings) ||
        !read_number("Flour, in grams:", 0, 100000, &flour) ||
        !read_number("Sugar, in grams:", 0, 100000, &sugar) || !read_number("Eggs:", 0, 1000, &eggs))
        return false;
    recipe->flour_grams = flour;
    recipe->sugar_grams = sugar;
    recipe->eggs = eggs;
    return true;
}

struct recipe scaled(struct recipe recipe, long servings) {
    scale(&recipe, servings); // the parameter is a copy: the record of the caller stays as it was
    return recipe;
}

void scale(struct recipe *recipe, long servings) {
    double factor = (double)servings / recipe->servings;
    recipe->servings = servings;
    recipe->flour_grams *= factor;
    recipe->sugar_grams *= factor;
    recipe->eggs *= factor;
}

// A pointer to const: the record is not copied, and the function cannot change it.
void print_recipe(const char *title, const struct recipe *recipe) {
    printf("%s: %s for %ld, with %.1f g of flour, %.1f g of sugar and %.1f eggs\n", title, recipe->name,
           recipe->servings, recipe->flour_grams, recipe->sugar_grams, recipe->eggs);
}
