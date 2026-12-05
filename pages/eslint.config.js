// The rules of eslint for the scripts of the site: names that are not declared, not used or declared twice, var and
// loose comparisons. They all run in Node.js.
const rules = {
  eqeqeq: "error",
  "no-redeclare": "error",
  "no-shadow": "error",
  "no-undef": "error",
  "no-unused-vars": "error",
  "no-var": "error",
  "prefer-const": "error",
};

export default [
  { ignores: ["build/"] },
  {
    files: ["**/*.js"],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: "module",
      globals: { console: "readonly", process: "readonly" },
    },
    rules,
  },
];
