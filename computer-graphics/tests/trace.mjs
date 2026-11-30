// Runs a script of the area under Node.js with three.js, dat.gui and the page replaced by recorders, and
// prints every call the script makes to them: each object it creates, each property it sets and each
// method it calls, in order. A recorder returns a new recorder for anything it is asked; in arithmetic, a
// property that was never set reads as 0. Nothing is drawn, so the trace shows what the script asks of
// three.js, not what a browser would show.
//
//   node tests/trace.mjs scene <module>   the scene: imports <module>, loads each model it asks for with a
//                                         stand-in, then presses keys, picks GUI options and runs frames
//   node tests/trace.mjs scene-early-roll <module>
//                                         the scene with only Mew loaded: the GUI ticks RollX and frames
//                                         run before Pickle Rick loads
//   node tests/trace.mjs script <file>    a classic script that finds THREE as a global, then two frames
import { existsSync, readFileSync } from "node:fs";
import { registerHooks } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";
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
const find = (test) => calls.filter(test);
const method = (suffix) => find((call) => call.name.endsWith(suffix));
const loads = () => method(".load");
function uncaught(run) {
    try {
        run();
    } catch (error) {
        out(`uncaught ${error.name}: ${error.message}`);
    }
}
function dispatch(type, event) {
    const listeners = method(".addEventListener").filter(
        (call) => call.args[0] === type,
    );
    for (const call of listeners) uncaught(() => call.args[1](event));
}

async function scene(file, early) {
    // The modules the scene imports from the web, each a set of recorders.
    const source = readFileSync(file, "utf8");
    const threeNames = [
        ...new Set(source.match(/(?<=\bTHREE\.)[A-Za-z]\w*/g) ?? []),
    ];
    const stubs = {
        "three.module.js": threeNames
            .map((n) => `export const ${n} = r("THREE.${n}");`)
            .join("\n"),
        "stats.module.js": `export default r("Stats");`,
        "dat.gui.module.js": `export const GUI = r("GUI");`,
        "GLTFLoader.js": `export const GLTFLoader = r("GLTFLoader");`,
        "OrbitControls.js": `export const OrbitControls = r("OrbitControls");`,
    };
    registerHooks({
        resolve(specifier, context, next) {
            if (/^https?:/.test(specifier))
                return { url: specifier, shortCircuit: true };
            return next(specifier, context);
        },
        load(url, context, next) {
            if (!/^https?:/.test(url)) return next(url, context);
            const stub = stubs[url.split("/").pop()];
            if (stub === undefined) throw new Error(`no stand-in for ${url}`);
            return {
                format: "module",
                shortCircuit: true,
                source: `const r = globalThis.recorderNamed;\n${stub}`,
            };
        },
    });
    globalThis.recorderNamed = recorder;
    Object.assign(globalThis, page);

    step(
        "The module runs: init() builds the scene and animate() draws the first frame",
    );
    await import(pathToFileURL(path.resolve(file)).href);

    const clips = [
        { name: "Float" },
        { name: "metarig|SunAction" },
        { name: "Spin" },
    ];
    const models = loads().filter((call) => typeof call.args[1] === "function");
    const loadModel = (call) => {
        const [url, onLoad] = call.args;
        out(`(loaded ${url})`);
        const animations = url.includes("mew") ? clips : [];
        uncaught(() =>
            onLoad({ scene: recorder(`gltf(${show(url)}).scene`), animations }),
        );
    };
    const rollField = () =>
        find((call) => call.args[1] === "RollX")[0]?.args[0];

    if (early) {
        step("Only Mew loads, so the GUI is there and Pickle Rick is not yet");
        const mew = models.filter((call) => call.args[0].includes("mew"));
        mew.forEach(loadModel);
        step(
            "The GUI ticks RollX before Pickle Rick loads, and two frames run",
        );
        rollField().RollX = true;
        uncaught(frame);
        uncaught(frame);
        step("The other models load, and a frame turns Pickle Rick about x");
        models.filter((call) => !mew.includes(call)).forEach(loadModel);
        uncaught(frame);
        return;
    }

    step(
        "Each model loads, in the order the scene asks for them; Mew has three animations",
    );
    models.forEach(loadModel);

    step("A frame with every model in place");
    uncaught(frame);

    step(
        "Keys W, A, S, D, Shift and Ctrl move the target of the orbit controls; Q does nothing",
    );
    for (const [key, keyCode] of [
        ["W", 87],
        ["A", 65],
        ["S", 83],
        ["D", 68],
        ["Shift", 16],
        ["Ctrl", 17],
        ["Q", 81],
    ]) {
        out(`(key ${key})`);
        dispatch("keydown", { keyCode });
    }

    const onChange = method(".onChange")[0]?.args[0];
    const actionField = find((call) => call.args[1] === "Action")[0]?.args[0];
    if (onChange && actionField) {
        step(
            "The GUI picks the animation Float, then Static Pose, which stops every animation",
        );
        for (const choice of ["Float", "Static Pose"]) {
            out(`(Action: ${choice})`);
            actionField.Action = choice;
            uncaught(onChange);
        }
    }

    const roll = rollField();
    if (roll) {
        step(
            "The GUI ticks RollX, RollY and RollZ, and a frame turns Pickle Rick about each axis",
        );
        for (const axis of ["RollX", "RollY", "RollZ"]) roll[axis] = true;
        uncaught(frame);
    }

    step("The window becomes 800 by 600 pixels");
    Object.assign(size, { innerWidth: 800, innerHeight: 600 });
    dispatch("resize", {});

    step("Files the scene asks for, next to index.html");
    for (const call of loads()) {
        const url = call.args[0];
        const where = path.join(path.dirname(file), url);
        out(`${url}: ${existsSync(where) ? "present" : "missing"}`);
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
if (mode === "scene" && file) await scene(file, false);
else if (mode === "scene-early-roll" && file) await scene(file, true);
else if (mode === "script" && file) script(file);
else {
    process.stderr.write(
        "usage: node tests/trace.mjs scene | scene-early-roll <module> | script <file>\n",
    );
    process.exit(2);
}
