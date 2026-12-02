// A scripted session: opens the page of the web service in a browser without a window, uses its controls and prints what is
// on the screen as text. It says what each step shows, and stops with an error when a step does not do it.
import { setTimeout as wait } from "node:timers/promises";

import { Browser } from "./browser.mjs";

const URL_OF_PAGE =
    process.env.SCENE_URL ??
    "http://web/computer-graphics/threejs-scene/index.html";
const COLUMNS = 96;
const ROWS = 27;
// The character of each colour of the scene, and some of its shades.
const PALETTE = {
    " ": [
        [135, 206, 235],
        [170, 205, 205],
    ],
    ".": [
        [240, 205, 140],
        [200, 165, 110],
        [150, 120, 75],
    ],
    "&": [
        [60, 135, 75],
        [30, 80, 45],
    ],
    O: [
        [245, 245, 245],
        [200, 200, 205],
    ],
    "%": [
        [145, 135, 125],
        [100, 95, 90],
        [180, 175, 165],
    ],
    "#": [
        [125, 75, 40],
        [80, 45, 25],
    ],
    "=": [
        [195, 65, 55],
        [130, 45, 40],
    ],
    ":": [
        [110, 140, 150],
        [150, 190, 205],
    ],
    "|": [
        [60, 65, 75],
        [30, 30, 35],
    ],
};

function nearestCharacter(color) {
    let best = { distance: Infinity };
    for (const [character, shades] of Object.entries(PALETTE)) {
        for (const shade of shades) {
            const distance = Math.hypot(...color.map((v, i) => v - shade[i]));
            if (distance < best.distance) best = { distance, character };
        }
    }
    return best.character;
}

const colors = process.stdout.isTTY && !process.env.NO_COLOR;

function show(picture) {
    for (let row = 0; row < ROWS; row += 1) {
        let line = "";
        for (let column = 0; column < COLUMNS; column += 1) {
            const color = picture.pixel(
                Math.floor(((column + 0.5) * picture.width) / COLUMNS),
                Math.floor(((row + 0.5) * picture.height) / ROWS),
            );
            const character = nearestCharacter(color);
            line += colors
                ? `\x1b[48;2;${color.join(";")}m \x1b[0m`
                : character;
        }
        process.stdout.write(`  ${line.trimEnd()}\n`);
    }
}

let step = 0;
async function play(title, code, check, seconds = 0) {
    step += 1;
    process.stdout.write(`\n== ${step}. ${title}\n\n`);
    await browser.evaluate(`${code}; 0`);
    await browser.until(check);
    await wait(seconds * 1000);
    show(await browser.picture());
}

const setting = (property, value) =>
    `busStop.gui.controllersRecursive().find((c) => c.property === ${JSON.stringify(property)}).setValue(${JSON.stringify(value)})`;
const look = (from, at) =>
    `busStop.camera.position.set(${from}); busStop.controls.target.set(${at}); busStop.controls.update()`;
const part = (name) => `busStop.scene.getObjectByName("${name}")`;

const browser = await Browser.open(URL_OF_PAGE);
try {
    await browser.until(
        "!!globalThis.busStop && !document.getElementById('loading')",
    );
    await browser.evaluate(
        "busStop.stats.dom.remove(); busStop.gui.hide(); document.getElementById('keys').remove()",
    );
    await play(
        "The bus stop: a boulder, a cactus, a snowman on holiday and a barrel wait for the bus.",
        "0",
        "busStop.renderer.info.render.triangles > 10000",
    );
    process.stdout.write(
        "\n  ' ' sky   . sand   & cactus   O snow   % stone   # wood   = red   : glass and water   | iron and coal\n",
    );
    await play(
        "Closer, the cactus says hello. The panel of the page has its three moves.",
        `${look([-2.6, 2.2, 6], [-1.7, 1.3, 1.1])}; ${setting("action", "Wave")}`,
        `${part("right arm")}.quaternion.z < -0.2`,
    );
    await play(
        "The barrel rolls about z, 3 radians a second, on a fast or on a slow display.",
        `${setting("action", "Static Pose")}; ${look([4.6, 2, 6.2], [3, 0.9, 1.2])}; ${setting("z", true)}`,
        `Math.abs(${part("barrel")}.quaternion.z) > 0.5`,
    );
    await play(
        "Five in the afternoon: the sun is low in the west, and the shadows are long.",
        `${setting("z", false)}; ${look([2.5, 7, 12], [0.5, 0.5, 0])}; ${setting("hour", 17)}`,
        "busStop.scene.children.some((one) => one.isDirectionalLight && one.position.x < -15 && one.position.y < 6)",
        0.8,
    );
    await play(
        "The triangles under the colours.",
        `${look([-0.5, 2.2, 5.5], [0.2, 1.1, 1])}; ${setting("wireframe", true)}`,
        `${part("snowman")}.children.every((one) => one.material.wireframe)`,
        0.8,
    );
    if (browser.messages.length > 0) {
        throw new Error(`the console says:\n${browser.messages.join("\n")}`);
    }
    process.stdout.write(
        "\nThe demo is over, and the bus has not come. ./run computer-graphics/threejs-scene run prints the address of the page.\n",
    );
} finally {
    await browser.close();
}
