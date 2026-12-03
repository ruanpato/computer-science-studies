// A scripted session of the visualiser, in the terminal: it serves build/page/ as a static host does, opens the page in
// Chromium without a window, and chooses, types, clicks and presses keys as a visitor does. After each action it prints
// what the page shows, and exits with status 1 at the first step that is not what it should be. --no-color, the NO_COLOR
// variable or an output that is not a terminal turn the colours off.
import { Page, serve } from "../tests/browser.js";

const colour =
  !process.argv.includes("--no-color") &&
  !process.env.NO_COLOR &&
  process.stdout.isTTY === true;
const paint = (code) => (text) =>
  colour ? `\u001b[${code}m${text}\u001b[0m` : text;
const bold = paint("1");
const green = paint("32");
const red = paint("31");
const yellow = paint("33");

const say = (text) => console.log(`   ${text}`);

/** Stops the session when the page does not show what it should. */
function check(what, got, want) {
  if (JSON.stringify(got) !== JSON.stringify(want)) {
    throw new Error(
      `${what}: the page shows ${JSON.stringify(got)}, and it should be ${JSON.stringify(want)}`,
    );
  }
}

let site;
let page;
let step = 0;

const title = (text) => {
  step += 1;
  console.log(`\n${bold(`== Step ${step}. ${text}`)}`);
};

const text = (id) =>
  page.run((name) => document.getElementById(name).textContent, id);

/** Chooses an option of a list, or types a text in a field. */
const fill = (id, value) =>
  page.run(
    (name, wanted) => {
      const element = document.getElementById(name);
      element.value = wanted;
      const type = element.tagName === "SELECT" ? "change" : "input";
      element.dispatchEvent(new Event(type, { bubbles: true }));
    },
    id,
    value,
  );

/** The word with its place in brackets, the marked states of the drawing and the sentence of the step. */
async function show() {
  const seen = await page.run(() => {
    const texts = (query) =>
      [...document.querySelectorAll(query)].map((each) => each.textContent);
    return {
      states: texts(".state text"),
      active: texts(".state.active text"),
      read: texts(".tape .read").join(""),
      word: document.getElementById("word").value,
      answer: document.getElementById("answer").textContent,
      status: document.getElementById("status").textContent,
    };
  });
  const rest = seen.word.slice(seen.read.length);
  const marks = seen.states.map((name) =>
    seen.active.includes(name) ? yellow(`(${name})`) : ` ${name} `,
  );
  say(`${`${seen.read}▸${rest}`.padEnd(8)} ${marks.join(" ")}`);
  return seen;
}

async function session() {
  title("The page opens from a static host");
  site = await serve(new URL("../build/page/", import.meta.url));
  page = await Page.open(site.url);
  const requests = [...page.requests.values()].filter(
    ({ url }) => !url.startsWith("data:"),
  );
  for (const { url, status } of requests) {
    say(`${status}  ${new URL(url).pathname}`);
  }
  check(
    "the files",
    requests.map(
      ({ url, status }) => `${url.slice(site.url.length)} ${status}`,
    ),
    [" 200", "style.css 200", "visualiser.js 200"],
  );
  say(green("Three files, and nothing from any other place."));

  title("The sample automata of the toolkit");
  const samples = await page.run(() =>
    [...document.getElementById("sample").options]
      .filter((option) => option.value)
      .map((option) => [option.value, option.textContent]),
  );
  check("the number of samples", samples.length, 6);
  for (const [file, name] of samples) {
    await fill("sample", file);
    const drawn = await page.run(() => [
      document.querySelectorAll("#drawing .state").length,
      document.querySelectorAll("#drawing .edge text").length,
    ]);
    say(`${name.padEnd(34)} ${drawn[0]} states, ${drawn[1]} arrows`);
  }

  title("A word, step by step, in an ε-NFA: the marked states are a set");
  await fill("sample", "zorg-numbers.fa");
  await fill("word", "-10.1");
  const sets = [];
  for (;;) {
    const { active, answer, status } = await show();
    say(`         ${status}`);
    sets.push(active.join(" "));
    if (answer !== "not read to the end") {
      check("the answer", answer, "✔ accepted");
      break;
    }
    await page.click("#step");
  }
  check("the states", sets, [
    "begin sign",
    "sign",
    "int",
    "int",
    "point",
    "frac",
  ]);
  say(green("Accepted: the last set has an accepting state."));

  title("The espresso machine plays by itself, and rejects a word");
  await fill("sample", "coffee-machine.fa");
  await fill("word", "qhh");
  await fill("speed", "400");
  await page.click("#play");
  await page.until(() =>
    document.getElementById("answer").textContent.includes("rejected"),
  );
  await show();
  say(await text("status"));
  say(green("One real and a quarter is too much for it."));

  title("The keyboard: End, Home and the arrows on the buttons");
  await fill("word", "qhq");
  await page.run(() => document.getElementById("play").focus());
  const answers = [];
  for (const key of ["End", "ArrowLeft", "Home", "ArrowRight"]) {
    await page.press(key);
    say(`key ${key}`);
    const { read } = await show();
    answers.push(read);
  }
  check("the symbols read", answers, ["qhq", "qh", "", "q"]);

  title("One language, three automata");
  await fill("sample", "third-from-last.fa");
  await fill("word", "110100");
  for (const [form, states] of [
    ["written", 4],
    ["dfa", 8],
    ["minimal", 8],
  ]) {
    await page.click(`[value=${form}]`);
    await page.run(() => document.getElementById("play").focus());
    await page.press("End");
    const seen = await show();
    check(`the states of "${form}"`, seen.states.length, states);
    check(`the answer of "${form}"`, seen.answer, "✔ accepted");
    say(`         ${await text("summary")}`);
  }
  say(await text("form-note"));

  title("An automaton from a regular expression");
  await fill("expression", "(a|b)*abb");
  await page.click("#expression-form button");
  say(await text("summary"));
  await page.click("[value=minimal]");
  say(await text("form-note"));
  await fill("word", "ababb");
  await page.run(() => document.getElementById("play").focus());
  await page.press("End");
  const { answer, states } = await show();
  check("the answer", [answer, states.length], ["✔ accepted", 4]);

  title("An automaton of the visitor, with a mistake in it");
  await page.click("[value=written]");
  await fill("text", "start nap\nnap purr -> nap\n");
  await page.until(
    () => document.getElementById("text-error").textContent !== "",
  );
  const error = await text("text-error");
  say(error);
  check("the line of the mistake", error.slice(0, 7), "line 2:");
  await fill(
    "text",
    "start nap\naccept nap\nnap z -> nap\nnap ! -> <b>up</b>\n",
  );
  await page.until(
    () => document.getElementById("text-error").textContent === "",
  );
  await fill("word", "zz!");
  await page.run(() => document.getElementById("play").focus());
  await page.press("End");
  check("the states", (await show()).states, ["nap", "<b>up</b>"]);
  say(green("A name that looks like HTML is only a name."));

  check("the console of the browser", page.messages, []);
  console.log(`\n${bold(`All ${step} steps passed.`)}`);
}

try {
  await session();
} catch (error) {
  console.log(red(`   FAILED: ${error.message}`));
  process.exitCode = 1;
} finally {
  await page?.close();
  site?.close();
}
