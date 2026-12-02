// Runs a study script of the area under Node.js with three.js and the page replaced by recorders, and
// prints every call the script makes to them: each object it creates, each property it sets and each
// method it calls, in order. A recorder returns a new recorder for anything it is asked; in arithmetic, a
// property that was never set reads as 0. Nothing is drawn, so the trace shows what the script asks of
// three.js, not what a browser would show.
//
//   node tests/trace.mjs script <file>    a classic script that finds THREE as a global, then two frames
import { readFileSync } from "node:fs";
import vm from "node:vm";

const NAME = Symbol("recorder name");
const calls = []; // { label, args } for every call made to a recorder
const counters = new Map();
const out = (line) => process.stdout.write(`${line}\n`);

function show(value) {
    if (
        value &&
        (typeof value === "object" || typeof value === "function") &&
        value[NAME]
    ) {
        return value[NAME];
    }
    if (typeof value === "function")
        return value.name ? `<function ${value.name}>` : "<function>";
    if (typeof value === "string") return JSON.stringify(value);
    if (Array.isArray(value)) {
        return `[${Array.from(value, (item, i) => (i in value ? show(item) : "<empty>")).join(", ")}]`;
    }
    if (value && typeof value === "object") {
        return `{${Object.entries(value)
            .map(([key, item]) => `${key}: ${show(item)}`)
            .join(", ")}}`;
    }
    return String(value);
}

// A recorder named `name`; `preset` holds properties that read without being recorded.
function recorder(name, preset = {}) {
    const props = new Map();
    return new Proxy(function () {}, {
        get(target, prop) {
            if (prop === NAME) return name;
            if (Object.hasOwn(preset, prop)) return preset[prop];
            if (prop === Symbol.toPrimitive) return () => 0;
            if (typeof prop === "symbol" || prop === "then") return undefined;
            if (!props.has(prop)) props.set(prop, recorder(`${name}.${prop}`));
            return props.get(prop);
        },
        set(target, prop, value) {
            out(`${name}.${String(prop)} = ${show(value)}`);
            props.set(prop, value);
            return true;
        },
        apply(target, self, args) {
            const label = `${name}(${args.map(show).join(", ")})`;
            calls.push({ name, label, args });
            out(label);
            return recorder(label);
        },
        construct(target, args) {
            const kind = name.split(".").pop();
            const count = (counters.get(kind) ?? 0) + 1;
            counters.set(kind, count);
            const id = `${kind}#${count}`;
            out(`${id} = new ${name}(${args.map(show).join(", ")})`);
            return recorder(id);
        },
    });
}

// The page: a window of 1280 by 720 pixels, a document, and a requestAnimationFrame that keeps the frame
// it was given until frame() runs it.
const size = { innerWidth: 1280, innerHeight: 720, devicePixelRatio: 1 };
const page = {
    window: recorder("window", size),
    document: recorder("document"),
    requestAnimationFrame: recorder("requestAnimationFrame"),
    console,
};
const pendingFrames = () =>
    calls
        .filter((call) => call.name === "requestAnimationFrame")
        .map((call) => call.args[0]);
let framesRun = 0;
function frame() {
    const next = pendingFrames()[framesRun];
    if (!next) {
        out("(no frame was requested)");
        return;
    }
    framesRun += 1;
    next();
}
const step = (text) => out(`\n# ${text}`);
function uncaught(run) {
    try {
        run();
    } catch (error) {
        out(`uncaught ${error.name}: ${error.message}`);
    }
}
function script(file) {
    const context = vm.createContext({ ...page, THREE: recorder("THREE") });
    step(`${file} runs as a classic script, with THREE as a global`);
    uncaught(() =>
        vm.runInContext(readFileSync(file, "utf8"), context, {
            filename: file,
        }),
    );
    for (let i = 1; i <= 2; i += 1) {
        step(`Frame ${i}`);
        uncaught(frame);
    }
}

const [mode, file] = process.argv.slice(2);
if (mode === "script" && file) script(file);
else {
    process.stderr.write("usage: node tests/trace.mjs script <file>\n");
    process.exit(2);
}
