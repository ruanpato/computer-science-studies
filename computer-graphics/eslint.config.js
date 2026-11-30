// The rules of eslint for the scripts of the area: names that are not declared, not used or declared twice,
// var, and loose comparisons. script.js is an ES module that runs in a browser, the study scripts are
// classic scripts that find THREE as a global, and the scripts of tests/ run with Node.js. script.js keeps the
// Stats import, the raycaster and the rotation object that nothing reads, so it is not checked for names
// that are not used.
const browser = {
  console: "readonly",
  document: "readonly",
  requestAnimationFrame: "readonly",
  window: "readonly",
};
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
  {
    files: ["threejs-scene/script.js"],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: "module",
      globals: browser,
    },
    rules: { ...rules, "no-unused-vars": "off" },
  },
  {
    files: ["eslint.config.js"],
    languageOptions: { ecmaVersion: 2024, sourceType: "module" },
    rules,
  },
  {
    files: ["threejs-basics/*.js"],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: "script",
      globals: { ...browser, THREE: "readonly" },
    },
    rules,
  },
  {
    files: ["tests/**/*.mjs"],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: "module",
      globals: {
        URL: "readonly",
        console: "readonly",
        fetch: "readonly",
        globalThis: "readonly",
        process: "readonly",
      },
    },
    rules,
  },
];
