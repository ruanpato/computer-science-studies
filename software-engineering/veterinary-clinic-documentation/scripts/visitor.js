// A visitor who follows the steps of the test cases in Chromium, without a window: types in the field under a label, presses
// the button and follows the link with a name, and reads the page. Each case starts from a new database, with the sample
// data, and without cookies.
import { execFileSync } from "node:child_process";
import path from "node:path";
import { setTimeout as wait } from "node:timers/promises";
import { Page } from "../../../theory-of-computation/automata-visualiser/tests/browser.js";
import { CLINIC, logInPassword } from "./documents.js";

const SITE = (process.env.CLINIC_URL ?? "http://web").replace(/\/$/, "");
const BASE = `${SITE}/software-engineering/veterinary-clinic/`;

/** Why a step cannot be done, as someone would say it. */
export class CannotDo extends Error {}

/** Runs SQL as the client of MariaDB does: the columns come with " | " between them, and the rows with " ; ". */
function database(sql) {
  const { DB_HOST, DB_USER, DB_PASSWORD, DB_NAME } = process.env;
  try {
    const output = execFileSync(
      "mariadb",
      [
        `--host=${DB_HOST ?? "web-db"}`,
        `--user=${DB_USER ?? "study"}`,
        "--default-character-set=utf8mb4",
        "--batch",
        "--raw",
        "--skip-column-names",
        DB_NAME ?? "study",
        "-e",
        sql,
      ],
      {
        env: { ...process.env, MYSQL_PWD: DB_PASSWORD ?? "study-local-only" },
        encoding: "utf8",
        stdio: ["ignore", "pipe", "pipe"],
      },
    );
    return {
      rows: output.trimEnd().replaceAll("\t", " | ").replaceAll("\n", " ; "),
    };
  } catch (error) {
    // The server answered that it does not accept the command; anything else is a problem of the run.
    if (/^ERROR (1|4)\d{3} \(/m.test(String(error.stderr))) {
      return { refused: String(error.stderr).trim() };
    }
    throw error;
  }
}

export class Visitor {
  static async arrive() {
    const visitor = new Visitor();
    visitor.page = await Page.open("data:text/html,<html class='ready'>");
    // The pages ask other sites for Bootstrap. Without it they have another look and the same text and buttons, and a run
    // does not depend on the internet.
    await visitor.page.send("Network.setBlockedURLs", {
      urls: [
        "*://*.bootstrapcdn.com/*",
        "*://*.jquery.com/*",
        "*://*.cloudflare.com/*",
        "*://*.jsdelivr.net/*",
        "*://*.googleapis.com/*",
      ],
    });
    return visitor;
  }

  leave() {
    return this.page.close();
  }

  /** A new database with the sample data, and a browser that was never here. */
  async startCase() {
    execFileSync("sh", [
      path.join(CLINIC, "tests", "load.sh"),
      "sample-data.sql",
    ]);
    await this.page.send("Network.clearBrowserCookies");
    this.answer = null;
    this.cookies = {};
  }

  /** Does something that may lead to another page, and waits for that page when it does. */
  async andWait(action, always = false) {
    const { page } = this;
    await page.run(() => {
      window.before = true;
      window.leaving = false;
      window.addEventListener("submit", () => {
        window.leaving = true;
      });
      window.addEventListener("click", ({ target }) => {
        window.leaving ||= Boolean(target.closest("a[href]"));
      });
    });
    await action();
    for (let left = 600; left > 0; left -= 1) {
      try {
        const arrived = await page.run(
          (leaves) =>
            window.before
              ? !leaves && !window.leaving
              : document.readyState === "complete",
          always,
        );
        if (arrived) {
          return;
        }
      } catch {
        // The page went away while it was asked.
      }
      await wait(50);
    }
    throw new Error("after 30 seconds the next page is not there");
  }

  async goTo(address) {
    await this.andWait(async () => {
      const url = new URL(address, BASE).href;
      const { errorText } = await this.page.send("Page.navigate", { url });
      if (errorText) {
        throw new Error(`${url}: ${errorText}`);
      }
    }, true);
  }

  /** Marks the field under a label, or the button or the link with a name, and returns its type. */
  async find(kind, name) {
    const type = await this.page.run(
      (what, text) => {
        document.querySelector("[data-found]")?.removeAttribute("data-found");
        const named = (query) =>
          [...document.querySelectorAll(query)].find(
            (each) => each.innerText.replace(/\s+/g, " ").trim() === text,
          );
        // The labels are not tied to the fields, so the field is the one beside the label, as it looks on the screen.
        const element = {
          field: () =>
            named("label")?.parentElement.querySelector(
              "input, select, textarea",
            ),
          button: () => named("button"),
          link: () => named("a"),
        }[what]();
        element?.setAttribute("data-found", "");
        return element ? (element.type ?? "") : null;
      },
      kind,
      name,
    );
    if (type === null) {
      throw new CannotDo(`no ${kind} "${name}"`);
    }
    return type;
  }

  async click(kind, name) {
    await this.find(kind, name);
    await this.andWait(() => this.page.click("[data-found]"));
  }

  /** What the page shows, with the spaces collapsed. */
  text() {
    return this.page.run(() =>
      document.body.innerText.replace(/\s+/g, " ").trim(),
    );
  }

  async cookie(name) {
    const { cookies } = await this.page.send("Network.getCookies", {
      urls: [BASE],
    });
    return cookies.find((each) => each.name === name)?.value;
  }

  // ---- The steps ----

  open({ page }) {
    return this.goTo(page);
  }

  async fill({ field, value }) {
    const type = await this.find("field", field);
    if (type === "date") {
      // The way to type a date depends on the language of the browser.
      await this.page.run((date) => {
        document.querySelector("[data-found]").value = date;
      }, value);
      return;
    }
    await this.page.run(() => document.querySelector("[data-found]").select());
    await this.page.write(value);
  }

  press({ name }) {
    return this.click("button", name);
  }

  follow({ name }) {
    return this.click("link", name);
  }

  async logIn({ email }) {
    await this.goTo("login.php");
    await this.fill({ field: "Email", value: email });
    await this.fill({ field: "Senha", value: logInPassword() });
    await this.press({ name: "Entrar" });
  }

  async register({ name, cpf, email, password, again }) {
    await this.goTo("register.php");
    for (const [field, value] of [
      ["Nome Completo", name],
      ["CPF", cpf],
      ["Celular", "12345"],
      ["Data de nascimento", "2001-02-03"],
      ["Email", email],
      ["Senha", password],
      ["Confirmar senha", again],
    ]) {
      await this.fill({ field, value });
    }
    await this.press({ name: "Confirmar cadastro" });
  }

  /** Sends a form that the page does not have. */
  post({ field, value, page }) {
    const send = (name, text, address) => {
      const form = document.body.appendChild(document.createElement("form"));
      form.method = "post";
      form.action = address;
      const input = form.appendChild(document.createElement("input"));
      input.name = name;
      input.value = text;
      form.submit();
    };
    return this.andWait(() => this.page.run(send, field, value, page), true);
  }

  query({ sql }) {
    this.answer = database(sql);
    if (
      this.answer.refused &&
      /^ERROR 1064|^ERROR 1146|^ERROR 1054/m.test(this.answer.refused)
    ) {
      throw new Error(`the case has a wrong command: ${this.answer.refused}`);
    }
  }

  async keepCookie({ cookie }) {
    this.cookies[cookie] = await this.cookie(cookie);
    if (!this.cookies[cookie]) {
      throw new CannotDo(`no cookie "${cookie}"`);
    }
  }

  // ---- The checks: each returns null when it is true, and what is there when it is not ----

  async isPage({ page, title }) {
    const here = await this.page.run(() => ({
      url: location.href,
      title: document.title,
      status: performance.getEntriesByType("navigation")[0].responseStatus,
    }));
    const address = here.url.replace(BASE, "");
    if (
      here.status === 200 &&
      address === page &&
      (title === undefined || here.title === title)
    ) {
      return null;
    }
    const status = here.status === 200 ? "" : `, HTTP ${here.status}`;
    return `\`${address}\`, "${here.title}"${status}`;
  }

  isAddress({ page }) {
    return this.isPage({ page });
  }

  async shows({ text }) {
    const all = await this.text();
    return all.includes(text) ? null : `"${all.slice(0, 80)}..."`;
  }

  async doesNotShow({ text }) {
    const all = await this.text();
    const at = all.indexOf(text);
    return at < 0 ? null : `"...${all.slice(at, at + 60).trim()}..."`;
  }

  async column({ column, values }) {
    const shown = await this.page.run((name) => {
      const heads = [...document.querySelectorAll("th")];
      const at = heads.findIndex((each) => each.innerText.trim() === name);
      return [...document.querySelectorAll("tbody tr")]
        .map((row) => row.cells[at]?.innerText.trim())
        .join(", ");
    }, column);
    return shown === values ? null : `\`${shown}\``;
  }

  async fieldHas({ field, value }) {
    await this.find("field", field);
    const there = await this.page.run(
      () => document.querySelector("[data-found]").value,
    );
    return there === value ? null : `\`${there}\``;
  }

  fieldIsEmpty({ field }) {
    return this.fieldHas({ field, value: "" });
  }

  answers({ rows }) {
    const { answer } = this;
    return answer.rows === rows ? null : `\`${answer.rows ?? answer.refused}\``;
  }

  refuses() {
    return this.answer.refused ? null : "";
  }

  async cookieChanged({ cookie }) {
    const now = await this.cookie(cookie);
    return now !== this.cookies[cookie] ? null : "";
  }

  async language({ language }) {
    const there = await this.page.run(() => document.documentElement.lang);
    return there === language ? null : `\`${there}\``;
  }

  async images() {
    // A page without images is not one whose images load.
    const missing = await this.page.run(() =>
      document.images.length
        ? [...document.images]
            .filter((each) => !each.naturalWidth)
            .map((each) => each.getAttribute("src"))
        : ["<img>: 0"],
    );
    return missing.length ? `\`${[...new Set(missing)].join("`, `")}\`` : null;
  }

  async labels() {
    const alone = await this.page.run(() => {
      const fields = [...document.querySelectorAll("input, select, textarea")];
      return fields.length
        ? fields.filter((each) => !each.labels.length).map(({ name }) => name)
        : ["<input>: 0"];
    });
    return alone.length ? `\`${alone.join("`, `")}\`` : null;
  }
}

/**
 * Follows the steps of a case, and stops at the first one that cannot be done or is not true. Returns null when all are, or
 * the place of the step and what was there, which is empty when there is nothing else to say. tell receives each step and what
 * came of it.
 */
export async function runCase(visitor, { steps }, tell = () => {}) {
  await visitor.startCase();
  for (const [index, step] of steps.entries()) {
    let seen = null;
    try {
      const result = await visitor[step.kind](step.values);
      seen = step.check ? result : null;
    } catch (error) {
      if (!(error instanceof CannotDo)) {
        throw error;
      }
      seen = error.message;
    }
    tell(step, seen);
    if (seen !== null) {
      return { step: index, seen };
    }
  }
  return null;
}
