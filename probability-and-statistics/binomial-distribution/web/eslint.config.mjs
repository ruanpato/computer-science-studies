// The rules of eslint for the web version: the recommended rules of typescript-eslint, names that are not
// declared, and strict comparisons.
import tseslint from "typescript-eslint";

export default [
    ...tseslint.configs.recommended,
    {
        files: ["src/**/*.ts", "src/**/*.tsx"],
        languageOptions: {
            globals: { console: "readonly", document: "readonly" },
        },
        rules: {
            eqeqeq: "error",
            "no-undef": "error",
        },
    },
    {
        files: ["src/**/*.test.tsx"],
        languageOptions: {
            globals: { expect: "readonly", test: "readonly" },
        },
    },
];
