// The rules of eslint for the tests and the demonstration. They run in Node.js and send functions to the browser, so the
// names of both are declared. The pages themselves have no script.
const names = (list) =>
  Object.fromEntries(list.split(" ").map((name) => [name, "readonly"]));

export default [
  {
    files: ["**/*.js"],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: "module",
      globals: names(
        "console process URL document window getComputedStyle location",
      ),
    },
    rules: {
      eqeqeq: "error",
      "no-shadow": "error",
      "no-undef": "error",
      "no-unused-vars": "error",
      "no-var": "error",
      "prefer-const": "error",
    },
  },
];
