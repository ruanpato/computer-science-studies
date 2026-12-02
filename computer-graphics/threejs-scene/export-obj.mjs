// Writes the objects of the scene as triangles, for programs that read OBJ files and not three.js.
//
//   node export-obj.mjs [folder]      writes bus-stop.obj and bus-stop.mtl to build/, or to the folder
import { mkdirSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import "./three-in-node.mjs";

const THREE = await import("three");
const { createObject } = await import("./build-objects.js");
const { OBJECTS } = await import("./objects.js");

const round = (value) => String(Number(value.toFixed(5)) + 0);

// The text of an OBJ file. The vertices are in the frame of the scene, with their normals, and each triangle is
// counter-clockwise when it is seen from outside.
export function toObj(descriptions) {
    const lines = ["mtllib bus-stop.mtl"];
    const colors = new Set();
    let before = 0; // vertices already written; the indices of OBJ start at 1
    for (const description of descriptions) {
        const model = createObject(description, (color) => {
            colors.add(color);
            return new THREE.MeshBasicMaterial({ name: color.slice(1), color });
        });
        model.updateMatrixWorld(true);
        lines.push(`o ${description.name.replaceAll(" ", "_")}`);
        model.traverse((part) => {
            if (!part.isMesh) return;
            const geometry = part.geometry
                .clone()
                .applyMatrix4(part.matrixWorld);
            const { position, normal } = geometry.attributes;
            for (const [name, values] of [
                ["v", position],
                ["vn", normal],
            ]) {
                for (let i = 0; i < values.count; i += 1) {
                    const point = [
                        values.getX(i),
                        values.getY(i),
                        values.getZ(i),
                    ];
                    lines.push(`${name} ${point.map(round).join(" ")}`);
                }
            }
            lines.push(`usemtl ${part.material.name}`);
            const { array } = geometry.index;
            for (let i = 0; i < array.length; i += 3) {
                const corners = [...array.slice(i, i + 3)].map(
                    (at) => before + at + 1,
                );
                lines.push(
                    `f ${corners.map((at) => `${at}//${at}`).join(" ")}`,
                );
            }
            before += position.count;
        });
    }
    return { obj: `${lines.join("\n")}\n`, mtl: toMtl(colors) };
}

// One material for each colour, named after it. Kd has the values of the colour as they are written in CSS (sRGB),
// from 0 to 1.
function toMtl(colors) {
    return [...colors]
        .map((color) => {
            const channels = [1, 3, 5].map((at) =>
                round(Number.parseInt(color.slice(at, at + 2), 16) / 255),
            );
            return `newmtl ${color.slice(1)}\nKd ${channels.join(" ")}\n`;
        })
        .join("");
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
    const folder =
        process.argv[2] ?? fileURLToPath(new URL("./build", import.meta.url));
    const { obj, mtl } = toObj(OBJECTS);
    mkdirSync(folder, { recursive: true });
    writeFileSync(path.join(folder, "bus-stop.obj"), obj);
    writeFileSync(path.join(folder, "bus-stop.mtl"), mtl);
    const count = (start) => obj.split(`\n${start} `).length - 1;
    process.stdout.write(
        `${folder}: bus-stop.obj has ${count("o")} objects, ${count("v")} vertices and ${count("f")} triangles; ` +
            `bus-stop.mtl has ${mtl.split("newmtl").length - 1} materials\n`,
    );
}
