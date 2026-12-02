// The rules of eslint for the scripts of the area: names that are not declared, not used or declared twice,
// var, and loose comparisons. The scripts of the scene are ES modules that run in a browser, the study scripts
// are classic scripts that find THREE as a global, and the .mjs files run with Node.js.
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
    files: ["threejs-scene/*.js"],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: "module",
      globals: {
        ...browser,
        HTMLInputElement: "readonly",
        globalThis: "readonly",
      },
    },
    rules,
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
    files: ["**/*.mjs"],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: "module",
      globals: {
        Buffer: "readonly",
        URL: "readonly",
        WebSocket: "readonly",
        console: "readonly",
        fetch: "readonly",
        globalThis: "readonly",
        process: "readonly",
      },
    },
    rules,
  },
];
