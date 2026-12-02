// The page in a real browser: what it loads, what it says, what it draws and what its controls do. SCENE_URL names
// another server than the web service.
import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import { setTimeout as wait } from "node:timers/promises";

import { Browser } from "./browser.mjs";
import { OBJECTS } from "../objects.js";

const URL_OF_PAGE =
    process.env.SCENE_URL ??
    "http://web/computer-graphics/threejs-scene/index.html";
const SIZE = [960, 540];

let browser;
before(async () => {
    browser = await Browser.open(URL_OF_PAGE, ...SIZE);
    await browser.until(
        "!!globalThis.busStop && !document.getElementById('loading')",
    );
    // The numbers of the frame counter are never the same twice.
    await browser.evaluate("busStop.stats.dom.remove()");
});
after(() => browser.close());

// Runs some code in the page, waits for it to be drawn and takes a picture.
async function pictureAfter(code = "0") {
    await browser.evaluate(
        `${code}; new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done())))`,
    );
    return browser.picture();
}

// How many pixels of two pictures are clearly different, and the middle of them.
function difference(one, other) {
    let count = 0;
    const sum = [0, 0];
    for (let y = 0; y < one.height; y += 1) {
        for (let x = 0; x < one.width; x += 1) {
            const a = one.pixel(x, y);
            const b = other.pixel(x, y);
            if (a.every((value, i) => Math.abs(value - b[i]) <= 12)) continue;
            count += 1;
            sum[0] += x;
            sum[1] += y;
        }
    }
    return { count, middle: sum.map((value) => value / count) };
}

const near = (color, expected, margin) =>
    color.every((value, i) => Math.abs(value - expected[i]) <= margin);

test("every request is answered by the same server, and the console stays empty", () => {
    const requests = [...browser.requests.values()];
    const here = new URL("../..", URL_OF_PAGE).href;
    const others = requests.filter(
        ({ url }) => !url.startsWith(here) && !url.startsWith("data:"),
    );
    assert.deepEqual(others, []);
    assert.deepEqual(
        requests.filter(({ status }) => status !== 200),
        [],
    );
    const files = requests.map(({ url }) => url.split("/").at(-1));
    for (const file of [
        "script.js",
        "three.module.js",
        "three.core.js",
        "OrbitControls.js",
    ]) {
        assert.ok(files.includes(file), `${file} in ${files.join(", ")}`);
    }
    assert.deepEqual(browser.messages, []);
});

test("the canvas has a sky, sand and many colours in between", async () => {
    const picture = await pictureAfter();
    assert.deepEqual([picture.width, picture.height], SIZE);
    const colors = new Set();
    for (let y = 0; y < picture.height; y += 1) {
        for (let x = 0; x < picture.width; x += 1) {
            colors.add(picture.pixel(x, y).join());
        }
    }
    assert.ok(colors.size > 5000, `${colors.size} colours`);
    assert.ok(near(picture.pixel(480, 20), [135, 206, 235], 2));
    const sand = picture.pixel(300, 480);
    assert.ok(sand[0] > sand[1] && sand[1] > sand[2] + 30, `sand is ${sand}`);
});

test("each object is on the screen: without it, the picture changes", async () => {
    const all = await pictureAfter();
    for (const { name } of [...OBJECTS, { name: "ground" }]) {
        const object = `busStop.scene.getObjectByName(${JSON.stringify(name)})`;
        const without = await pictureAfter(`${object}.visible = false`);
        const { count } = difference(all, without);
        assert.ok(count > 1000, `${name}: ${count} pixels`);
        const again = await pictureAfter(`${object}.visible = true`);
        assert.equal(difference(all, again).count, 0, `${name} comes back`);
    }
});

test("without lights, everything but the sky and the fog is black", async () => {
    const strengths = (sun, sky) =>
        `for (const c of busStop.gui.controllersRecursive()) {
       if (c.property === "sun") c.setValue(${sun});
       if (c.property === "sky") c.setValue(${sky});
     }`;
    const before_ = await pictureAfter();
    const dark = await pictureAfter(strengths(0, 0));
    assert.ok(
        near(dark.pixel(300, 500), [0, 0, 0], 12),
        `${dark.pixel(300, 500)}`,
    );
    assert.ok(near(dark.pixel(480, 20), [135, 206, 235], 2));
    const again = await pictureAfter(strengths(2.6, 1.6));
    assert.equal(difference(before_, again).count, 0);
});

// The worked example of ../notes/three-js-scenes.md, with the sun at 10 in the morning.
test("a grey plate on the ground has the colour of the Lambert formula", async () => {
    const picture = await pictureAfter(`{
        const { THREE, camera, controls, scene } = busStop;
        const plate = new THREE.Mesh(
            new THREE.PlaneGeometry(4, 4),
            new THREE.MeshLambertMaterial({ color: 0x808080, fog: false }),
        );
        plate.name = "plate";
        plate.rotation.x = -Math.PI / 2;
        plate.position.set(0, 0.05, 9);
        scene.add(plate);
        controls.target.copy(plate.position);
        camera.position.set(0, 8, 9.01);
    }`);
    const color = picture.pixel(SIZE[0] / 2, SIZE[1] / 2);
    assert.ok(near(color, [137, 134, 127], 3), `${color}`);
    await pictureAfter(`
        busStop.scene.remove(busStop.scene.getObjectByName("plate"));
        busStop.gui.controllers.at(-1).object.resetView()`);
});

test("the cactus waves with one arm, and the static pose is the first picture again", async () => {
    // The panel shows the name of the action, which is a change too.
    const still = await pictureAfter("busStop.gui.hide()");
    const choose = (action) =>
        `busStop.gui.controllers[0].setValue(${JSON.stringify(action)}); 0`;
    await browser.evaluate(choose("Wave"));
    const at = await browser.evaluate(`(() => {
    const { THREE, camera, scene } = busStop;
    const p = scene.getObjectByName("right arm").getWorldPosition(new THREE.Vector3()).project(camera);
    return [(p.x + 1) * ${SIZE[0] / 2}, (1 - p.y) * ${SIZE[1] / 2}];
  })()`);
    let most = { count: 0 };
    for (let i = 0; i < 6; i += 1) {
        await wait(150);
        const moved = difference(still, await browser.picture());
        if (moved.count > most.count) most = moved;
    }
    assert.ok(most.count > 300, `${most.count} pixels`);
    const away = Math.hypot(most.middle[0] - at[0], most.middle[1] - at[1]);
    assert.ok(away < 80, `the change is ${away} pixels from the arm`);
    const back = await pictureAfter(choose("Static Pose"));
    assert.equal(difference(still, back).count, 0);
    await browser.evaluate("busStop.gui.show(); 0");
});

test("a click on a box rolls the barrel, and another one stops it", async () => {
    const angle = () =>
        browser.evaluate(
            "busStop.scene.getObjectByName('barrel').quaternion.angleTo(new busStop.THREE.Quaternion())",
        );
    const box = await browser.evaluate(`(() => {
    const roll = busStop.gui.folders.find((folder) => folder._title === "Barrel roll");
    const { x, y, width, height } = roll.controllers[2].domElement.querySelector("input").getBoundingClientRect();
    return [x + width / 2, y + height / 2];
  })()`);
    assert.equal(await angle(), 0);
    await browser.click(box);
    await browser.until("busStop.settings.barrelRoll.z");
    await wait(700);
    assert.ok((await angle()) > 0.3);
    await browser.click(box);
    await browser.until("!busStop.settings.barrelRoll.z");
    await pictureAfter();
    const stopped = await angle();
    await wait(400);
    assert.equal(await angle(), stopped);
    assert.equal(
        await browser.evaluate("document.activeElement === document.body"),
        true,
    );
});

const view = () =>
    browser.evaluate(
        "[...busStop.controls.target.toArray(), ...busStop.camera.position.toArray()]",
    );

test("after a click in the panel, the keys walk in the direction of the view, and not through the ground", async () => {
    const start = await view();
    await browser.key("KeyW", 0.6);
    const forward = await view();
    const step = forward.map((value, i) => value - start[i]);
    // The camera and its target go the same way, level, and away from where the camera was.
    for (const i of [0, 1, 2])
        assert.ok(Math.abs(step[i] - step[i + 3]) < 1e-3);
    assert.ok(Math.abs(step[1]) < 1e-3);
    const looking = [start[0] - start[3], start[2] - start[5]];
    const along =
        (step[0] * looking[0] + step[2] * looking[1]) / Math.hypot(...looking);
    assert.ok(
        along > 0.5 && Math.abs(along - Math.hypot(step[0], step[2])) < 1e-3,
    );
    await browser.key("KeyQ", 1.5);
    const down = await view();
    assert.ok(Math.abs(down[1] - 0.3) < 1e-6 && down[4] > down[1]);
});

test("dragging turns the camera about its target, and the button takes it back", async () => {
    const reset = "busStop.gui.controllers.at(-1).object.resetView()";
    await browser.evaluate(reset);
    const start = await view();
    await browser.drag([300, 400], [420, 400]);
    await pictureAfter();
    const turned = await view();
    const distance = (at) =>
        Math.hypot(at[0] - at[3], at[1] - at[4], at[2] - at[5]);
    assert.ok(Math.hypot(turned[3] - start[3], turned[5] - start[5]) > 1);
    assert.ok(Math.abs(distance(turned) - distance(start)) < 1e-3);
    assert.deepEqual(turned.slice(0, 3), start.slice(0, 3));
    await browser.evaluate(reset);
    for (const [i, value] of (await view()).entries()) {
        assert.ok(Math.abs(value - start[i]) < 1e-6);
    }
});

test("the picture follows the size of the window without stretching", async () => {
    await browser.resize(600, 600);
    await browser.until("busStop.renderer.domElement.width === 600");
    assert.equal(await browser.evaluate("busStop.camera.aspect"), 1);
    const square = await pictureAfter();
    assert.deepEqual([square.width, square.height], [600, 600]);
    assert.ok(near(square.pixel(150, 100), [135, 206, 235], 2));
    await browser.resize(...SIZE);
    await browser.until(`busStop.renderer.domElement.width === ${SIZE[0]}`);
});

test("after all that, the console is still empty", () => {
    assert.deepEqual(browser.messages, []);
});
