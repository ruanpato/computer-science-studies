// The rules of eslint for the web version: the recommended rules of typescript-eslint for src/, and for the
// scripts and tests, which run in Node.js, names that are not declared; strict comparisons everywhere.
import tseslint from "typescript-eslint";

const node = {
  console: "readonly",
  process: "readonly",
  URL: "readonly",
};

export default [
  { ignores: ["build/"] },
  ...tseslint.configs.recommended,
  { rules: { eqeqeq: "error" } },
  {
    files: ["scripts/**/*.js", "tests/**/*.js", "eslint.config.js"],
    languageOptions: { globals: node },
    rules: { "no-undef": "error" },
  },
];
