// Gives Node.js the same names that the import map of index.html gives the browser. Import this file first, and then the
// modules of the scene with import().
import { existsSync } from "node:fs";
import { registerHooks } from "node:module";

const THREE_FILE = new URL("./build/three/three.module.js", import.meta.url);

if (!existsSync(THREE_FILE)) {
    process.stderr.write(
        "three.js is not in build/three: run sh copy-three.sh first.\n",
    );
    process.exit(1);
}

registerHooks({
    resolve(specifier, context, next) {
        return specifier === "three"
            ? { url: THREE_FILE.href, shortCircuit: true }
            : next(specifier, context);
    },
});
