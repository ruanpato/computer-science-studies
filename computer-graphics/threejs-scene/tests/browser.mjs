// A browser without a window, driven through the Chrome DevTools Protocol with what Node.js already has. It opens one
// page, keeps every request and every message of the console, and takes pictures of what is on the screen.
import { spawn } from "node:child_process";
import { once } from "node:events";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { setTimeout as wait } from "node:timers/promises";
import { inflateSync } from "node:zlib";

const CHROMIUM = process.env.CHROMIUM ?? "chromium-headless-shell";

export class Browser {
    requests = new Map(); // id -> { url, status }, with the error as the status when there was no answer
    messages = []; // what the console showed, and the errors that nobody caught
    #answers = new Map();
    #lastId = 0;

    static async open(url, width = 960, height = 540) {
        const browser = new Browser();
        await browser.#start();
        await browser.resize(width, height);
        await browser.#send("Page.navigate", { url });
        return browser;
    }

    async #start() {
        this.folder = mkdtempSync(path.join(tmpdir(), "bus-stop-"));
        // The container has no sandbox to give, and no graphics card: the page is ours, and SwiftShader draws it.
        this.process = spawn(
            CHROMIUM,
            [
                "--no-sandbox",
                "--enable-unsafe-swiftshader",
                "--disable-background-networking",
                "--remote-debugging-port=0",
                `--user-data-dir=${this.folder}`,
                "about:blank",
            ],
            { stdio: ["ignore", "ignore", "pipe"] },
        );
        const address = await new Promise((resolve, reject) => {
            let log = "";
            this.process.on("error", reject);
            this.process.on("exit", (code) =>
                reject(new Error(`${CHROMIUM} ended with ${code}:\n${log}`)),
            );
            this.process.stderr.on("data", (text) => {
                log += text;
                const found = /DevTools listening on (ws:\/\/([^/]+)\S*)/.exec(
                    log,
                );
                if (found) resolve(found[2]);
            });
        });
        this.process.removeAllListeners("exit");
        const pages = await (await fetch(`http://${address}/json/list`)).json();
        const page = pages.find((target) => target.type === "page");
        this.socket = new WebSocket(page.webSocketDebuggerUrl);
        await new Promise((resolve, reject) => {
            this.socket.onopen = resolve;
            this.socket.onerror = () =>
                reject(new Error("no answer from Chromium"));
        });
        this.socket.onmessage = ({ data }) => this.#receive(JSON.parse(data));
        for (const domain of ["Page", "Network", "Runtime", "Log"]) {
            await this.#send(`${domain}.enable`);
        }
    }

    #send(method, params = {}) {
        this.#lastId += 1;
        const id = this.#lastId;
        this.socket.send(JSON.stringify({ id, method, params }));
        return new Promise((resolve, reject) => {
            this.#answers.set(id, { method, resolve, reject });
        });
    }

    #receive({ id, method, params, result, error }) {
        if (id) {
            const answer = this.#answers.get(id);
            this.#answers.delete(id);
            if (error)
                answer.reject(new Error(`${answer.method}: ${error.message}`));
            else answer.resolve(result);
            return;
        }
        switch (method) {
            case "Network.requestWillBeSent":
                this.requests.set(params.requestId, {
                    url: params.request.url,
                    status: "no answer",
                });
                break;
            case "Network.responseReceived":
                this.requests.get(params.requestId).status =
                    params.response.status;
                break;
            case "Network.loadingFailed":
                this.requests.get(params.requestId).status = params.errorText;
                break;
            case "Runtime.consoleAPICalled":
                this.messages.push(
                    `console.${params.type}: ${params.args.map((arg) => arg.value ?? arg.description).join(" ")}`,
                );
                break;
            case "Runtime.exceptionThrown":
                this.messages.push(
                    `uncaught: ${params.exceptionDetails.exception?.description ?? params.exceptionDetails.text}`,
                );
                break;
            case "Log.entryAdded":
                // Chromium says this of its own pictures, which read the pixels that a page drew.
                if (/GPU stall due to ReadPixels/.test(params.entry.text))
                    break;
                this.messages.push(
                    `${params.entry.level}: ${params.entry.text}`,
                );
                break;
        }
    }

    // The value of an expression in the page. It waits for a promise.
    async evaluate(expression) {
        const { result, exceptionDetails } = await this.#send(
            "Runtime.evaluate",
            {
                expression,
                awaitPromise: true,
                returnByValue: true,
            },
        );
        if (exceptionDetails) {
            throw new Error(
                exceptionDetails.exception?.description ??
                    exceptionDetails.text,
            );
        }
        return result.value;
    }

    // Waits until an expression is true in the page.
    async until(expression, seconds = 20) {
        for (let left = seconds * 10; left > 0; left -= 1) {
            if (await this.evaluate(expression)) return;
            await wait(100);
        }
        const failed = [...this.requests.values()]
            .filter(({ status }) => status !== 200)
            .map(({ url, status }) => `${url}: ${status}`);
        throw new Error(
            [
                `after ${seconds} seconds, this is not true in the page: ${expression}`,
                ...failed,
                ...this.messages,
            ].join("\n"),
        );
    }

    resize(width, height) {
        return this.#send("Emulation.setDeviceMetricsOverride", {
            width,
            height,
            deviceScaleFactor: 1,
            mobile: false,
        });
    }

    async key(code, seconds) {
        const key = code.replace("Key", "").toLowerCase();
        await this.#send("Input.dispatchKeyEvent", {
            type: "keyDown",
            code,
            key,
        });
        await wait(seconds * 1000);
        await this.#send("Input.dispatchKeyEvent", {
            type: "keyUp",
            code,
            key,
        });
    }

    async drag([x, y], [toX, toY]) {
        const mouse = (type, at) =>
            this.#send("Input.dispatchMouseEvent", {
                type,
                x: at[0],
                y: at[1],
                button: "left",
                buttons: type === "mouseReleased" ? 0 : 1,
                clickCount: 1,
            });
        await mouse("mousePressed", [x, y]);
        await mouse("mouseMoved", [(x + toX) / 2, (y + toY) / 2]);
        await mouse("mouseMoved", [toX, toY]);
        await mouse("mouseReleased", [toX, toY]);
    }

    async click([x, y]) {
        await this.drag([x, y], [x, y]);
    }

    // What is on the screen, as a PNG and as pixels.
    async picture() {
        const { data } = await this.#send("Page.captureScreenshot", {
            format: "png",
        });
        const png = Buffer.from(data, "base64");
        return { png, ...decodePng(png) };
    }

    async close() {
        if (this.socket && this.process.exitCode === null) {
            const ended = once(this.process, "exit");
            // The answer may not come, because the browser that would give it is closing.
            this.#send("Browser.close");
            await ended;
        } else {
            this.process.kill();
        }
        this.process.stderr.destroy();
        rmSync(this.folder, { recursive: true, force: true, maxRetries: 5 });
    }
}

// The pixels of a PNG with 8 bits for each of red, green and blue, with or without alpha, as Chromium writes it.
export function decodePng(png) {
    const width = png.readUInt32BE(16);
    const height = png.readUInt32BE(20);
    const [depth, type, , , interlaced] = png.subarray(24);
    if (depth !== 8 || ![2, 6].includes(type) || interlaced) {
        throw new Error(
            `a PNG that is not expected: depth ${depth}, type ${type}`,
        );
    }
    const channels = type === 6 ? 4 : 3;
    const parts = [];
    for (let at = 8; at < png.length;) {
        const length = png.readUInt32BE(at);
        if (png.toString("latin1", at + 4, at + 8) === "IDAT") {
            parts.push(png.subarray(at + 8, at + 8 + length));
        }
        at += length + 12;
    }
    // Each line starts with a filter, which says from which neighbours its bytes are a difference.
    const lines = inflateSync(Buffer.concat(parts));
    const stride = width * channels;
    const bytes = new Uint8Array(stride * height);
    for (let y = 0; y < height; y += 1) {
        const filter = lines[y * (stride + 1)];
        for (let i = 0; i < stride; i += 1) {
            const left = i >= channels ? bytes[y * stride + i - channels] : 0;
            const up = y > 0 ? bytes[(y - 1) * stride + i] : 0;
            const corner =
                y > 0 && i >= channels
                    ? bytes[(y - 1) * stride + i - channels]
                    : 0;
            const guess = [
                0,
                left,
                up,
                (left + up) >> 1,
                paeth(left, up, corner),
            ];
            bytes[y * stride + i] =
                lines[y * (stride + 1) + 1 + i] + guess[filter];
        }
    }
    const pixel = (x, y) => {
        const at = y * stride + x * channels;
        return [bytes[at], bytes[at + 1], bytes[at + 2]];
    };
    return { width, height, pixel };
}

function paeth(left, up, corner) {
    const guess = left + up - corner;
    const distances = [left, up, corner].map((value) =>
        Math.abs(guess - value),
    );
    const nearest = Math.min(...distances);
    return [left, up, corner][distances.indexOf(nearest)];
}
