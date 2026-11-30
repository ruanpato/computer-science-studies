// Loads each page of one work of the area from the web service and prints the status of every request:
// the page, each local file it references and, for a module script, each file it asks three.js to load.
// Files on other sites are listed and not requested, since the services network has no internet access.
// It exits with 1 when a page, or a file a page references, does not load; the files a script asks for
// are only listed.
//
//   node tests/served.mjs <work> [base]    for example: node tests/served.mjs threejs-scene
//                                           base is http://web unless given, e.g. http://127.0.0.1:8080
import { readdirSync } from "node:fs";

const [work, base = "http://web"] = process.argv.slice(2);
if (!work) {
    process.stderr.write("usage: node tests/served.mjs <work> [base]\n");
    process.exit(2);
}
const root = `${base.replace(/\/$/, "")}/computer-graphics/${work}/`;
const out = (line) => process.stdout.write(`${line}\n`);
const outside = (ref) => /^https?:/.test(ref);
const PAGE_REF = /\b(?:src|href)=["']([^"']+)["']/g;
const SCRIPT_REF = /(?:\.load\(\s*|\bfrom\s+)["']([^"']+)["']/g;
let failures = 0;

async function get(url) {
    try {
        const response = await fetch(url);
        return { status: response.status, text: await response.text() };
    } catch (error) {
        return {
            status: `no answer (${error.cause?.code ?? error.message})`,
            text: "",
        };
    }
}

// The references of a text that are not in a comment line.
const refs = (text, pattern) => {
    const code = text
        .split("\n")
        .filter((line) => !/^\s*\/\//.test(line))
        .join("\n");
    return [...code.matchAll(pattern)].map((match) => match[1]);
};

for (const page of readdirSync(work)
    .filter((f) => f.endsWith(".html"))
    .sort()) {
    const pageUrl = new URL(page, root);
    const { status, text } = await get(pageUrl);
    out(`${page}: ${status}`);
    if (status !== 200) failures += 1;
    for (const ref of refs(text, PAGE_REF)) {
        if (outside(ref)) {
            out(`  ${ref}: on another site, not requested`);
            continue;
        }
        const file = await get(new URL(ref, pageUrl));
        out(`  ${ref}: ${file.status}`);
        if (file.status !== 200) failures += 1;
        if (!ref.endsWith(".js")) continue;
        for (const asked of refs(file.text, SCRIPT_REF)) {
            if (outside(asked)) {
                out(`    ${asked}: on another site, not requested`);
            } else {
                out(
                    `    ${asked}: ${(await get(new URL(asked, pageUrl))).status}`,
                );
            }
        }
    }
}
process.exit(failures === 0 ? 0 : 1);
