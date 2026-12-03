// The rules of eslint for the page: the recommended rules of typescript-eslint, strict comparisons, and no text that
// becomes HTML, so that the name of a state is only ever a text. The scripts and the tests run in Node.js, and the tests
// send functions to the browser, so both kinds of names are declared for them.
import tseslint from "typescript-eslint";

const names = (list) =>
  Object.fromEntries(list.split(" ").map((name) => [name, "readonly"]));

export default [
  { ignores: ["build/"] },
  ...tseslint.configs.recommended,
  {
    rules: {
      eqeqeq: "error",
      "no-restricted-properties": [
        "error",
        ...["innerHTML", "outerHTML", "insertAdjacentHTML"].map((property) => ({
          property,
          message: "Use textContent and createElement.",
        })),
      ],
    },
  },
  {
    files: ["scripts/**/*.js", "tests/**/*.js", "eslint.config.js"],
    languageOptions: {
      globals: {
        ...names("console process URL fetch WebSocket performance"),
        ...names("document window getComputedStyle matchMedia Event"),
      },
    },
    rules: { "no-undef": "error" },
  },
];
