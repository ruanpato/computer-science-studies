// Connects the parts to public/index.html: the text of the automaton is read on every change, drawn as written, as a
// DFA or as a minimal DFA, and the word runs through what is drawn.
import type { Automaton, Kind } from "./automaton.js";
import { TooManyStates, determinize, minimize } from "./convert.js";
import { format, parse } from "./format.js";
import { edgesOf, layout } from "./layout.js";
import { Player } from "./player.js";
import { parseExpression, thompson } from "./regex.js";
import { trace } from "./run.js";
import type { Step } from "./run.js";
import { SAMPLES } from "./samples.js";
import { count, describe, showWord, tell, verdict } from "./story.js";
import { drawingView, tableView, tapeView } from "./view.js";
import type { View } from "./view.js";

/** The text of each sample, by file name. scripts/build-page.js writes it before this script. */
declare const SAMPLE_FILES: Record<string, string>;

// The largest drawing that is still of use, and the largest DFA that the page builds.
const MAX_DRAWN = { states: 40, arrows: 100 };
const MAX_DFA = 400;
const MAX_FILE = 1_000_000;

// How long the page waits after a key before it reads the text of the automaton again, in milliseconds.
const TYPING = 200;

function byId<T extends Element = HTMLElement>(id: string): T {
  const found = document.getElementById(id);
  if (found === null) {
    throw new Error(`public/index.html has no element with the id "${id}"`);
  }
  return found as Element as T;
}

const elements = {
  sample: byId<HTMLSelectElement>("sample"),
  about: byId("about"),
  form: byId<HTMLFormElement>("word-form"),
  word: byId<HTMLInputElement>("word"),
  words: byId("words"),
  play: byId<HTMLButtonElement>("play"),
  back: byId<HTMLButtonElement>("back"),
  step: byId<HTMLButtonElement>("step"),
  reset: byId<HTMLButtonElement>("reset"),
  controls: byId("controls"),
  speed: byId<HTMLSelectElement>("speed"),
  tape: byId("tape"),
  answer: byId("answer"),
  status: byId("status"),
  result: byId("result"),
  drawing: byId("drawing"),
  summary: byId("summary"),
  forms: [...document.querySelectorAll<HTMLInputElement>("[name=form]")],
  formNote: byId("form-note"),
  table: byId("table"),
  text: byId<HTMLTextAreaElement>("text"),
  textError: byId("text-error"),
  file: byId<HTMLInputElement>("file"),
  written: byId("written"),
  expressionForm: byId<HTMLFormElement>("expression-form"),
  expression: byId<HTMLInputElement>("expression"),
  expressionError: byId("expression-error"),
};

/** What the text of the visitor says, and the form of it that is on the page. */
let source: { automaton: Automaton; kind: Kind };
let shown: Automaton;
let views: View[] = [];
let tape = tapeView("");
let steps: Step[] = [];

const player = new Player(
  {
    set: (action, milliseconds) => window.setTimeout(action, milliseconds),
    clear: (timer) => window.clearTimeout(timer),
  },
  showStep,
);

// ---- The run ----

function loadWord(): void {
  const word = elements.word.value;
  steps = trace(shown, word);
  tape = tapeView(word);
  elements.tape.replaceChildren(tape.element);
  player.load(steps.length - 1);
}

function showStep(): void {
  const { position } = player;
  const word = elements.word.value;
  const step = steps[position];
  const next = [...word][position] ?? null;
  views.forEach((view) => view.show(step, next));
  tape.show(position);

  const answer = verdict(shown, steps, position);
  elements.result.dataset.answer = answer ?? "";
  elements.answer.textContent =
    answer === "accepted"
      ? "✔ accepted"
      : answer === "rejected"
        ? "✘ rejected"
        : player.playing
          ? "reading…"
          : "not read to the end";
  elements.status.textContent = tell(shown, word, steps, position);

  elements.play.textContent = player.playing ? "Pause" : "Play";
  // With the attribute "disabled" a button would drop the focus of whoever is using the keyboard.
  const disable = (button: HTMLButtonElement, disabled: boolean) =>
    button.setAttribute("aria-disabled", String(disabled));
  disable(elements.back, player.atStart);
  disable(elements.reset, player.atStart);
  disable(elements.step, player.atEnd);
  followRun();
}

/** Scrolls a drawing that is wider than the page, so that the states of the run can be seen. */
function followRun(): void {
  const { drawing } = elements;
  const active = [...drawing.querySelectorAll(".state.active")];
  if (active.length === 0 || drawing.scrollWidth <= drawing.clientWidth) {
    return;
  }
  const frame = drawing.getBoundingClientRect();
  const boxes = active.map((state) => state.getBoundingClientRect());
  const left = Math.min(...boxes.map((box) => box.left));
  const right = Math.max(...boxes.map((box) => box.right));
  if (left < frame.left || right > frame.right) {
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    drawing.scrollBy({
      left: (left + right) / 2 - (frame.left + frame.right) / 2,
      behavior: calm ? "auto" : "smooth",
    });
  }
}

// ---- The automaton ----

function chosenForm(): string {
  return elements.forms.find((input) => input.checked)?.value ?? "written";
}

/** Shows the form that is chosen: as written, the DFA of the subset construction, or the minimal DFA. */
function showForm(): void {
  const { automaton, kind } = source;
  let note = "";
  shown = automaton;
  try {
    const form = chosenForm();
    if (form !== "written") {
      const isDfa = automaton.kind() === "dfa";
      const dfa =
        isDfa && form === "minimal"
          ? automaton
          : determinize(automaton, MAX_DFA);
      shown = form === "minimal" ? minimize(dfa) : dfa;
      note = `As written it has ${count(automaton.size, "state")}; the ${form === "minimal" ? "smallest DFA" : "DFA of the subset construction"} has ${shown.size}.`;
    }
  } catch (error) {
    if (!(error instanceof TooManyStates)) {
      throw error;
    }
    elements.forms[0].checked = true;
    note = `The subset construction passed ${MAX_DFA} states, so the automaton is shown as written.`;
  }
  elements.formNote.textContent = note;

  const summary = describe(shown, shown === automaton ? kind : "dfa");
  elements.summary.textContent = summary;
  const arrows = edgesOf(shown).length;
  const table = tableView(shown);
  elements.table.replaceChildren(table.element);
  views = [table];
  if (shown.size > MAX_DRAWN.states || arrows > MAX_DRAWN.arrows) {
    const message = document.createElement("p");
    message.textContent = `${count(shown.size, "state")} and ${count(arrows, "arrow")} are too many to draw here: the page draws up to ${MAX_DRAWN.states} states and ${MAX_DRAWN.arrows} arrows. The word still runs, and the table shows where. The command fa dot of the toolkit writes a file for Graphviz.`;
    elements.drawing.replaceChildren(message);
  } else {
    const drawing = drawingView(shown, layout(shown));
    drawing.element.setAttribute(
      "aria-label",
      `Drawing. ${summary} The transition table below says the same in words.`,
    );
    elements.drawing.replaceChildren(drawing.element);
    views.push(drawing);
  }
  elements.written.textContent = format(shown);
  loadWord();
}

/** The lines of comment at the top of a file, as one text. */
function introduction(text: string): string {
  const lines = text.split("\n").map((line) => line.trim());
  const end = lines.findIndex((line) => !line.startsWith("#"));
  return lines
    .slice(0, end < 0 ? lines.length : end)
    .map((line) => line.replace(/^#+\s*/, ""))
    .join(" ");
}

/** Reads the text of the automaton. A mistake leaves the last good one on the page, and the answer is false. */
function readText(): boolean {
  const text = elements.text.value;
  let message = "";
  try {
    source = parse(text);
  } catch (error) {
    message = (error as Error).message;
  }
  elements.textError.textContent = message
    ? `${message}. The page still shows the last automaton without mistakes.`
    : "";
  elements.text.setAttribute("aria-invalid", String(message !== ""));
  elements.result.classList.toggle("stale", message !== "");
  if (message === "") {
    elements.about.textContent = introduction(text);
    showForm();
  }
  return message === "";
}

/** Puts an automaton in the place of the one on the page, with the words to try. */
function replaceText(text: string, words: string[]): void {
  elements.text.value = text;
  elements.forms[0].checked = true;
  elements.word.value = words[0] ?? "";
  elements.words.replaceChildren(
    ...words.map((word) => {
      const item = document.createElement("li");
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = word === "" ? "ε" : word;
      button.setAttribute("aria-label", `Try ${showWord(word)}`);
      button.addEventListener("click", () => {
        elements.word.value = word;
        loadWord();
      });
      item.append(button);
      return item;
    }),
  );
  if (!readText()) {
    showForm();
  }
}

function chooseSample(file: string): void {
  const sample = SAMPLES.find((each) => each.file === file);
  if (sample) {
    elements.sample.value = file;
    replaceText(SAMPLE_FILES[file], sample.words);
  }
}

function ownAutomaton(): void {
  elements.sample.value = "";
}

async function openFile(file: File): Promise<void> {
  ownAutomaton();
  if (file.size > MAX_FILE) {
    elements.textError.textContent = `${file.name} is too large: the page reads files of up to ${MAX_FILE / 1e6} MB.`;
    return;
  }
  // A byte order mark stays in the text, as it does for the toolkit, which says where it is.
  const decoder = new TextDecoder("utf-8", { ignoreBOM: true });
  replaceText(decoder.decode(await file.arrayBuffer()), []);
}

function buildExpression(): void {
  const expression = elements.expression.value;
  let message = "";
  try {
    const automaton = thompson(parseExpression(expression));
    ownAutomaton();
    replaceText(
      `# Thompson's construction of ${expression || "the empty expression"}\n${format(automaton)}`,
      [],
    );
  } catch (error) {
    message = (error as Error).message;
  }
  elements.expressionError.textContent = message;
  elements.expression.setAttribute("aria-invalid", String(message !== ""));
}

// ---- The controls ----

elements.play.addEventListener("click", () =>
  player.playing ? player.pause() : player.play(),
);
elements.back.addEventListener("click", () => player.goTo(player.position - 1));
elements.step.addEventListener("click", () => player.goTo(player.position + 1));
elements.reset.addEventListener("click", () => player.goTo(0));
elements.controls.addEventListener("keydown", (event) => {
  const target = {
    ArrowLeft: player.position - 1,
    ArrowRight: player.position + 1,
    Home: 0,
    End: Infinity,
  }[event.key];
  const onButton = event.target instanceof HTMLButtonElement;
  const plain = !event.ctrlKey && !event.altKey && !event.metaKey;
  if (target !== undefined && onButton && plain) {
    event.preventDefault();
    player.goTo(target);
  }
});
elements.speed.addEventListener("change", () => {
  player.delay = Number(elements.speed.value);
});
elements.word.addEventListener("input", loadWord);
elements.form.addEventListener("submit", (event) => {
  event.preventDefault();
  player.goTo(0);
  player.play();
});

for (const { file, title } of SAMPLES) {
  elements.sample.append(new Option(title, file));
}
elements.sample.addEventListener("change", () =>
  chooseSample(elements.sample.value),
);
elements.forms.forEach((input) => input.addEventListener("change", showForm));

let typing = 0;
elements.text.addEventListener("input", () => {
  ownAutomaton();
  window.clearTimeout(typing);
  typing = window.setTimeout(readText, TYPING);
});
elements.file.addEventListener("change", () => {
  const [file] = elements.file.files ?? [];
  if (file) {
    void openFile(file);
    elements.file.value = ""; // so that the same file can be opened again after a change
  }
});
elements.expressionForm.addEventListener("submit", (event) => {
  event.preventDefault();
  buildExpression();
});

player.delay = Number(elements.speed.value);
chooseSample(SAMPLES[0].file);
document.documentElement.classList.add("ready");
