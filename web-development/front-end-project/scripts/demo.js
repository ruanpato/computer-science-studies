// A scripted visit to the site, in the terminal: it opens the pages in Chromium without a window and uses only the keyboard,
// as a visitor without a mouse does. After each step it prints what a screen reader finds where the focus is, and it exits
// with status 1 at the first step that is not what it should be. --no-color, the NO_COLOR variable or an output that is not
// a terminal turn the colours off.
import {
  PAGES,
  WIDTHS,
  colourPairs,
  contrast,
  controls,
  openBrowser,
  visit,
} from "../tests/site.js";

const colour =
  !process.argv.includes("--no-color") &&
  !process.env.NO_COLOR &&
  process.stdout.isTTY === true;
const paint = (code) => (text) =>
  colour ? `\u001b[${code}m${text}\u001b[0m` : text;
const bold = paint("1");
const green = paint("32");
const red = paint("31");

let step = 0;
const title = (text) => {
  step += 1;
  console.log(`\n${bold(`== Step ${step}. ${text}`)}`);
};
const say = (text) => console.log(`   ${text}`);
function check(what, got, want) {
  if (got !== want) {
    throw new Error(
      `${what}: the page has "${got}", and it should have "${want}"`,
    );
  }
}

const page = await openBrowser();

/** Presses Tab until the focus is on a control with this name, and prints each one on the way. */
async function tabTo(name) {
  for (let left = 12; left > 0; left -= 1) {
    await page.press("Tab");
    const id = await page.run(() => {
      const each = document.activeElement;
      return each.labels?.[0]?.innerText ?? each.innerText;
    });
    say(`Tab    ${id}`);
    if (id === name) {
      return;
    }
  }
  throw new Error(`no control called "${name}" in 12 presses of Tab`);
}
const type = async (text, shown = text) => {
  await page.write(text);
  say(`types  ${shown}`);
};
const errors = () =>
  page.run(() =>
    [...document.querySelectorAll("input:user-invalid")].map(
      (each) => each.labels[0].innerText,
    ),
  );
const result = () =>
  page.run(() => {
    const done = document.querySelector(".done");
    return done.checkVisibility() ? done.innerText : "";
  });

try {
  title("The home page, as a screen reader lists its controls.");
  await visit(page, "home.html");
  for (const { role, name, description } of await controls(page)) {
    say(`${role.padEnd(8)} ${name}${description ? ` (${description})` : ""}`);
  }

  title(
    "The search takes a CEP and looks for nothing, because there is no server.",
  );
  await tabTo("CEP");
  await type("00000-000");
  await page.press("Enter");
  say(`Enter  ${green(await result())}`);
  check("the search", (await result()).startsWith("CEP completo."), true);

  title("To the log-in page, by the menu.");
  await tabTo("Entrar");
  await page.press("Enter");
  await page.until(
    () =>
      window.location.href.endsWith("log-in.html") &&
      document.readyState === "complete",
  );
  say(`Enter  ${await page.run(() => document.title)}`);

  title(
    "A wrong form: the browser stops it, and each error is tied to its field.",
  );
  await tabTo("E-mail");
  await type("capivara");
  await page.press("Enter");
  for (const { name, description } of await controls(page)) {
    if (description) {
      say(`Enter  ${name}: ${red(description)}`);
    }
  }
  check("the wrong fields", (await errors()).join(", "), "E-mail, Senha");

  title("The same form, right: the page says so, and nothing leaves it.");
  await page.press("End");
  await type("@example.com");
  await tabTo("Senha");
  await type("oito e mais", "a password");
  page.requests.clear();
  await page.press("Enter");
  say(`Enter  ${green(await result())}`);
  check("the wrong fields", (await errors()).join(", "), "");
  check("the requests", page.requests.size, 0);
  check("the address", await page.run(() => window.location.search), "");

  title(
    "The four pages at four widths: how many columns, and nothing wider than the screen.",
  );
  for (const name of PAGES) {
    const columns = [];
    for (const width of WIDTHS) {
      await page.resize(width, 800);
      await visit(page, name);
      const [wide, places] = await page.run(() => [
        document.documentElement.scrollWidth > window.innerWidth,
        new Set(
          [...document.querySelectorAll(".panel")].map(
            (each) => each.getBoundingClientRect().left,
          ),
        ).size,
      ]);
      check(`${name} at ${width} pixels is too wide`, wide, false);
      columns.push(`${width} px: ${places}`);
    }
    say(`${name.padEnd(20)} ${columns.join("   ")}`);
  }

  title(
    "The lowest contrast of a text, in each colour scheme. The least that WCAG 2.2 takes is 4.5.",
  );
  for (const scheme of ["light", "dark"]) {
    await page.prefer({ "prefers-color-scheme": scheme });
    let least = { value: 21 };
    for (const name of PAGES) {
      await visit(page, name);
      for (const { what, one, other, least: wanted } of await colourPairs(
        page,
      )) {
        const value = contrast(one, other);
        if (wanted === 4.5 && value < least.value) {
          least = { value, what: `${what}, ${name}` };
        }
      }
    }
    say(`${scheme.padEnd(5)}  ${least.value.toFixed(2)}  ${least.what}`);
    check("the contrast is enough", least.value >= 4.5, true);
  }
  console.log(`\n${green("The session ended as it should.")}`);
} catch (error) {
  console.log(red(`\nFAILED  ${error.message}`));
  process.exitCode = 1;
} finally {
  await page.close();
}
