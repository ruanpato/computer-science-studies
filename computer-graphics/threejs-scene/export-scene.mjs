// Writes the objects of the scene in the text format of computer-graphics/software-rasteriser, which draws them without
// three.js. The sizes, the places and the colours are the ones of objects.js.
//
//   node export-scene.mjs [file]      writes scenes/parts/bus-stop-objects.scene of that work, or the file
import { writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import { OBJECTS } from "./objects.js";

export const SCENE_FILE = new URL(
    "../software-rasteriser/scenes/parts/bus-stop-objects.scene",
    import.meta.url,
);

const numbers = (values) =>
    values.map((value) => Number(value.toFixed(5)) + 0).join(" ");

function partLines(part, indent) {
    const placement = ["at", "turn", "stretch"]
        .filter((word) => part[word])
        .map((word) => ` ${word} ${numbers(part[word])}`)
        .join("");
    const name = part.name ? [`${indent}# ${part.name}`] : [];
    if (!part.shape) {
        const inside = part.parts.flatMap((child) =>
            partLines(child, `${indent}  `),
        );
        return [
            ...name,
            `${indent}group${placement}`,
            ...inside,
            `${indent}end`,
        ];
    }
    const detail = part.detail ? ` detail ${part.detail.join(" ")}` : "";
    return [
        ...name,
        `${indent}${part.shape} ${numbers(part.size)}${placement}${detail} color ${part.color}`,
    ];
}

// The text of a .scene file with a group for each description.
export function toScene(descriptions) {
    const lines = [
        "# The objects of computer-graphics/threejs-scene/objects.js, written by export-scene.mjs of that work.",
        ...descriptions.flatMap((description) => partLines(description, "")),
    ];
    return `${lines.join("\n")}\n`;
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
    const file = process.argv[2] ?? fileURLToPath(SCENE_FILE);
    writeFileSync(file, toScene(OBJECTS));
    process.stdout.write(`${file}: ${OBJECTS.length} objects\n`);
}
