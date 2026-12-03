// What the tests and the demonstration use to look at the page: a server of static files on a free port of this machine,
// and Chromium without a window, driven through the Chrome DevTools Protocol with what Node.js already has.
import { spawn } from "node:child_process";
import { once } from "node:events";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import path from "node:path";
import { setTimeout as wait } from "node:timers/promises";

const CHROMIUM = process.env.CHROMIUM ?? "chromium-headless-shell";

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
};

/**
 * Serves the files of a folder under a prefix, as a static host serves a project, and nothing else. Anything that is
 * not there is a 404.
 */
export async function serve(folder, prefix = "/some/project/") {
  const server = createServer((request, response) => {
    const { pathname } = new URL(request.url, "http://localhost");
    const name = pathname.slice(prefix.length) || "index.html";
    try {
      if (!pathname.startsWith(prefix) || !/^[\w.-]+$/.test(name)) {
        throw new Error("not a file of the page");
      }
      const body = readFileSync(new URL(name, folder));
      response.writeHead(200, {
        "Content-Type": TYPES[path.extname(name)] ?? "application/octet-stream",
      });
      response.end(body);
    } catch {
      response.writeHead(404).end("not found");
    }
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  return {
    url: `http://127.0.0.1:${server.address().port}${prefix}`,
    close: () => server.close(),
  };
}

// The keys that the tests press, with what the protocol needs so that the browser also does what it does by itself.
const KEYS = {
  Tab: { code: "Tab", windowsVirtualKeyCode: 9 },
  Enter: { code: "Enter", windowsVirtualKeyCode: 13, text: "\r" },
  " ": { code: "Space", windowsVirtualKeyCode: 32, text: " " },
  End: { code: "End", windowsVirtualKeyCode: 35 },
  Home: { code: "Home", windowsVirtualKeyCode: 36 },
  ArrowLeft: { code: "ArrowLeft", windowsVirtualKeyCode: 37 },
  ArrowRight: { code: "ArrowRight", windowsVirtualKeyCode: 39 },
  ArrowDown: { code: "ArrowDown", windowsVirtualKeyCode: 40 },
};

export class Page {
  /** Every request, by its id, as { url, status }; without an answer the status says why. */
  requests = new Map();
  /** What the console showed, and the errors that nobody caught. */
  messages = [];
  #answers = new Map();
  #lastId = 0;

  static async open(url, { width = 1100, height = 900 } = {}) {
    const page = new Page();
    try {
      await page.#start();
      await page.resize(width, height);
      await page.go(url);
    } catch (error) {
      await page.close();
      throw error;
    }
    return page;
  }

  async #start() {
    this.folder = mkdtempSync(path.join(tmpdir(), "automata-"));
    // The container has no sandbox to give, and the page is ours.
    this.process = spawn(
      CHROMIUM,
      [
        "--no-sandbox",
        "--disable-gpu",
        "--disable-dev-shm-usage",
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
        const found = /DevTools listening on ws:\/\/([^/]+)\//.exec(log);
        if (found) {
          resolve(found[1]);
        }
      });
    });
    const targets = await (await fetch(`http://${address}/json/list`)).json();
    const target = targets.find(({ type }) => type === "page");
    this.socket = new WebSocket(target.webSocketDebuggerUrl);
    this.socket.onmessage = ({ data }) => this.#receive(JSON.parse(data));
    await once(this.socket, "open");
    for (const domain of ["Page", "Network", "Runtime", "Log", "DOM"]) {
      await this.send(`${domain}.enable`);
    }
  }

  send(method, params = {}) {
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
      if (error) {
        answer.reject(new Error(`${answer.method}: ${error.message}`));
      } else {
        answer.resolve(result);
      }
    } else if (method === "Network.requestWillBeSent") {
      const { url } = params.request;
      this.requests.set(params.requestId, { url, status: "no answer" });
    } else if (method === "Network.responseReceived") {
      const request = this.requests.get(params.requestId);
      request.status = params.response.status;
    } else if (method === "Network.loadingFailed") {
      this.requests.get(params.requestId).status = params.errorText;
    } else if (method === "Runtime.consoleAPICalled") {
      const texts = params.args.map((arg) => arg.value ?? arg.description);
      this.messages.push(`console.${params.type}: ${texts.join(" ")}`);
    } else if (method === "Runtime.exceptionThrown") {
      const { exception, text } = params.exceptionDetails;
      this.messages.push(`uncaught: ${exception?.description ?? text}`);
    } else if (method === "Log.entryAdded") {
      this.messages.push(`${params.entry.level}: ${params.entry.text}`);
    } else if (method === "Page.javascriptDialogOpening") {
      this.messages.push(`dialog: ${params.message}`);
      this.send("Page.handleJavaScriptDialog", { accept: true });
    }
  }

  async go(url) {
    this.requests.clear();
    this.messages.length = 0;
    await this.send("Page.navigate", { url });
    await this.until(
      () =>
        document.readyState === "complete" &&
        document.documentElement.classList.contains("ready"),
    );
  }

  /** Runs a function in the page, with arguments that fit in JSON, and returns what it returns. */
  async run(action, ...args) {
    const { result, exceptionDetails } = await this.send("Runtime.evaluate", {
      expression: `(${action})(...${JSON.stringify(args)})`,
      awaitPromise: true,
      returnByValue: true,
      userGesture: true,
    });
    if (exceptionDetails) {
      const { exception, text } = exceptionDetails;
      throw new Error(exception?.description ?? text);
    }
    return result.value;
  }

  /** Waits until a function is true in the page. The time is long because the machine can be busy. */
  async until(condition, ...args) {
    for (let left = 600; left > 0; left -= 1) {
      if (await this.run(condition, ...args)) {
        return;
      }
      await wait(50);
    }
    throw new Error(
      `after 30 seconds this is not true in the page: ${condition} ${JSON.stringify(args)}\n${this.messages.join("\n")}`,
    );
  }

  resize(width, height) {
    return this.send("Emulation.setDeviceMetricsOverride", {
      width,
      height,
      deviceScaleFactor: 1,
      mobile: false,
    });
  }

  /** What the visitor prefers, as in { "prefers-color-scheme": "dark" }. */
  prefer(features) {
    return this.send("Emulation.setEmulatedMedia", {
      features: Object.entries(features).map(([name, value]) => ({
        name,
        value,
      })),
    });
  }

  async press(key, modifiers = 0) {
    const params = { key, ...KEYS[key], modifiers };
    await this.send("Input.dispatchKeyEvent", { type: "keyDown", ...params });
    await this.send("Input.dispatchKeyEvent", {
      type: "keyUp",
      ...params,
      text: undefined,
    });
  }

  /** Writes in the field that has the focus, as a keyboard or an input method does. */
  write(text) {
    return this.send("Input.insertText", { text });
  }

  async click(selector) {
    const [x, y] = await this.run((query) => {
      const element = document.querySelector(query);
      element.scrollIntoView({ block: "center", behavior: "instant" });
      const box = element.getBoundingClientRect();
      return [box.x + box.width / 2, box.y + box.height / 2];
    }, selector);
    const mouse = { x, y, button: "left", clickCount: 1 };
    for (const type of ["mousePressed", "mouseReleased"]) {
      await this.send("Input.dispatchMouseEvent", { type, ...mouse });
    }
  }

  async chooseFile(selector, files) {
    const { root } = await this.send("DOM.getDocument");
    const { nodeId } = await this.send("DOM.querySelector", {
      nodeId: root.nodeId,
      selector,
    });
    await this.send("DOM.setFileInputFiles", { nodeId, files });
  }

  /** The role and the name of each thing that a screen reader finds, in order. */
  async spoken() {
    const { nodes } = await this.send("Accessibility.getFullAXTree");
    return nodes
      .filter((node) => !node.ignored)
      .map((node) => ({
        role: node.role?.value,
        name: node.name?.value ?? "",
      }));
  }

  async close() {
    this.process.removeAllListeners("exit");
    if (this.process.pid && this.process.exitCode === null) {
      const ended = once(this.process, "exit");
      if (this.socket?.readyState === WebSocket.OPEN) {
        // The answer may not come, because the browser that would give it is closing.
        this.send("Browser.close").catch(() => {});
      } else {
        this.process.kill();
      }
      await ended;
    }
    this.process.stderr.destroy();
    this.socket?.close();
    rmSync(this.folder, { recursive: true, force: true, maxRetries: 10 });
  }
}
