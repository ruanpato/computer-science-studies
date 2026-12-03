// The objects, the texture and the OBJ file, without a browser.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

import "../three-in-node.mjs";
import { ACTIONS, OBJECTS } from "../objects.js";
import { SAND_SIZE, sandPixels } from "../sand.js";

const THREE = await import("three");
const { createClips, createObject } = await import("../build-objects.js");
const { toObj } = await import("../export-obj.mjs");
const { SCENE_FILE, toScene } = await import("../export-scene.mjs");

const build = (description) =>
    createObject(description, () => new THREE.MeshBasicMaterial());

const read = (name) =>
    JSON.parse(readFileSync(new URL(name, import.meta.url), "utf8"));

test("the page runs the version of three.js of the lock file", () => {
    const wanted = read("../package-lock.json").packages["node_modules/three"];
    assert.equal(`0.${THREE.REVISION}.0`, wanted.version);
    assert.equal(read("../package.json").dependencies.three, wanted.version);
});

test("the objects are plain data: JSON keeps all of them", () => {
    assert.deepEqual(JSON.parse(JSON.stringify(OBJECTS)), OBJECTS);
    assert.deepEqual(JSON.parse(JSON.stringify(ACTIONS)), ACTIONS);
});

test("every object stands on the ground or a little in it", () => {
    for (const description of OBJECTS) {
        const box = new THREE.Box3().setFromObject(build(description), true);
        assert.ok(
            box.min.y <= 0.03 && box.max.y > 0.5,
            `${description.name} goes from ${box.min.y} to ${box.max.y}`,
        );
    }
});

test("a part is turned, stretched and placed in the frame of its group", () => {
    const model = build({
        at: [10, 0, 0],
        turn: [0, 90, 0],
        parts: [
            {
                shape: "box",
                size: [2, 2, 2],
                at: [0, 1, 3],
                stretch: [1, 2, 1],
            },
        ],
    });
    // Turned 90 degrees about y, what is 3 in front, on z, is 3 to the right, on x.
    const box = new THREE.Box3().setFromObject(model, true);
    const numbers = [...box.min.toArray(), ...box.max.toArray()];
    assert.deepEqual(
        numbers.map((value) => Math.round(value * 1e6) / 1e6 + 0),
        [12, -1, -1, 14, 3, 1],
    );
});

test("an unknown shape is refused", () => {
    assert.throws(
        () => build({ shape: "blob", size: [1] }),
        /no shape is named blob/,
    );
});

test("each action moves a part of the cactus and takes it back", () => {
    const cactus = build(OBJECTS.find(({ name }) => name === "cactus"));
    const clips = createClips(ACTIONS, cactus);
    assert.deepEqual(
        clips.map(({ name }) => name),
        ["Wave", "Hop", "Look for the bus"],
    );
    for (const clip of clips) {
        const mixer = new THREE.AnimationMixer(cactus);
        const state = () => {
            const numbers = [];
            cactus.updateMatrixWorld(true);
            cactus.traverse((part) =>
                numbers.push(...part.matrixWorld.elements),
            );
            return numbers;
        };
        const distance = (one, other) =>
            Math.max(...one.map((value, i) => Math.abs(value - other[i])));
        const still = state();
        mixer.clipAction(clip).play();
        mixer.update(clip.duration * 0.4);
        assert.ok(
            distance(still, state()) > 0.2,
            `${clip.name} moves something`,
        );
        mixer.update(clip.duration * 0.6 - 1e-6);
        assert.ok(
            distance(still, state()) < 1e-3,
            `${clip.name} ends as it began`,
        );
        mixer.stopAllAction();
        assert.ok(
            distance(still, state()) < 1e-9,
            `${clip.name} leaves nothing behind`,
        );
    }
});

test("an action of a part that does not exist is refused", () => {
    const actions = {
        Swim: [{ part: "fin", seconds: [0], turns: [[0, 0, 0]] }],
    };
    assert.throws(
        () => createClips(actions, build(OBJECTS[3])),
        /Swim: no part is named fin/,
    );
});

test("the sand repeats without a seam", () => {
    const pixels = sandPixels();
    assert.equal(pixels.length, SAND_SIZE * SAND_SIZE * 4);
    const red = (x, y) =>
        pixels[4 * ((y % SAND_SIZE) * SAND_SIZE + (x % SAND_SIZE))];
    // The mean difference between two neighbours, between the columns or the rows `at` and `at + 1`.
    const step = (at, inRows) => {
        let sum = 0;
        for (let i = 0; i < SAND_SIZE; i += 1) {
            const [one, other] = inRows
                ? [red(i, at), red(i, at + 1)]
                : [red(at, i), red(at + 1, i)];
            sum += Math.abs(one - other);
        }
        return sum / SAND_SIZE;
    };
    for (const inRows of [false, true]) {
        const inside = Array.from({ length: SAND_SIZE - 1 }, (_, at) =>
            step(at, inRows),
        );
        assert.ok(step(SAND_SIZE - 1, inRows) <= Math.max(...inside));
    }
});

// The volume inside the triangles of an OBJ file, with a sign: it is positive when they face outwards.
function volume(obj) {
    const points = [];
    let sum = 0;
    for (const line of obj.split("\n")) {
        const [kind, ...rest] = line.split(" ");
        if (kind === "v") points.push(new THREE.Vector3(...rest.map(Number)));
        if (kind !== "f") continue;
        const [a, b, c] = rest.map(
            (corner) => points[Number.parseInt(corner, 10) - 1],
        );
        sum += a.dot(new THREE.Vector3().crossVectors(b, c)) / 6;
    }
    return sum;
}

test("the OBJ file has closed shapes that face outwards, with the right volumes", () => {
    const { obj } = toObj([
        {
            name: "a box",
            at: [5, 1, 2],
            turn: [10, 20, 30],
            parts: [{ shape: "box", size: [1, 2, 3], color: "#ffffff" }],
        },
    ]);
    assert.ok(Math.abs(volume(obj) - 6) < 1e-3);
    for (const [shape, size, exact] of [
        ["sphere", [1], (4 / 3) * Math.PI],
        ["cylinder", [1, 1, 2], 2 * Math.PI],
        ["cylinder", [0, 1, 3], Math.PI],
    ]) {
        // A shape of flat faces inside a round one has a little less.
        const { obj: round } = toObj([
            { name: shape, shape, size, detail: [64, 48], color: "#ffffff" },
        ]);
        const share = volume(round) / exact;
        assert.ok(share > 0.99 && share < 1, `${shape} ${size}: ${share}`);
    }
});

test("the OBJ file of the scene has every object, and a material for each colour", () => {
    const { obj, mtl } = toObj(OBJECTS);
    assert.deepEqual(
        [...obj.matchAll(/^o (.*)$/gm)].map(([, name]) =>
            name.replaceAll("_", " "),
        ),
        OBJECTS.map(({ name }) => name),
    );
    const used = new Set(
        [...obj.matchAll(/^usemtl (.*)$/gm)].map(([, name]) => name),
    );
    const defined = [...mtl.matchAll(/^newmtl (.*)$/gm)].map(
        ([, name]) => name,
    );
    assert.deepEqual(new Set(defined), used);
    assert.equal(defined.length, used.size);
    assert.match(mtl, /newmtl f2c230\nKd 0.94902 0.76078 0.18824\n/);
});

test("the scene file of the software rasteriser has the objects of this scene", () => {
    assert.equal(
        readFileSync(SCENE_FILE, "utf8"),
        toScene(OBJECTS),
        "objects.js changed: run node export-scene.mjs, and then the tests of the rasteriser",
    );
    assert.equal(
        toScene([
            {
                name: "a hat",
                at: [0, 1, 0],
                parts: [
                    {
                        shape: "cylinder",
                        size: [0, 1 / 3, 1],
                        turn: [90, 0, 0],
                        detail: [8],
                        color: "#ff0000",
                    },
                ],
            },
        ])
            .split("\n")
            .slice(1)
            .join("\n"),
        "# a hat\ngroup at 0 1 0\n  cylinder 0 0.33333 1 turn 90 0 0 detail 8 color #ff0000\nend\n",
    );
});
