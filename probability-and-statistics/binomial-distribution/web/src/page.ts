// Connects the calculator to public/index.html: reads the form on every change, writes the five
// probabilities, the mean and the variance, and draws the distribution.
import {
  CONDITIONS,
  distribution,
  mean,
  probabilitiesOf,
  variance,
  type Condition,
} from "./binomial.js";
import { chartSvg } from "./chart.js";
import { readInputs, readProbability, type Field } from "./inputs.js";
import {
  formatPercentage,
  formatProbability,
  symbol,
  words,
} from "./report.js";
import { SCENARIOS } from "./scenarios.js";

const FIELDS: readonly Field[] = ["trials", "successes", "probability"];

function byId<T extends HTMLElement>(root: Document, id: string): T {
  const found = root.getElementById(id);
  if (found === null) {
    throw new Error(`public/index.html has no element with the id "${id}"`);
  }
  return found as T;
}

function isCondition(value: string): value is Condition {
  return (CONDITIONS as readonly string[]).includes(value);
}

function start(root: Document): void {
  const form = byId<HTMLFormElement>(root, "calculator");
  const fields = {
    trials: byId<HTMLInputElement>(root, "trials"),
    successes: byId<HTMLInputElement>(root, "successes"),
    probability: byId<HTMLInputElement>(root, "probability"),
  };
  const conditionField = byId<HTMLSelectElement>(root, "condition");
  const failure = byId<HTMLOutputElement>(root, "failure");
  const results = byId(root, "results");
  const answer = byId(root, "answer");
  const table = byId<HTMLTableSectionElement>(root, "probabilities");
  const summary = byId(root, "summary");
  const chart = byId(root, "chart");
  const story = byId(root, "story");

  const update = (): void => {
    const reading = readInputs({
      trials: fields.trials.value,
      successes: fields.successes.value,
      probability: fields.probability.value,
    });
    for (const field of FIELDS) {
      const message = reading.ok ? undefined : reading.errors[field];
      byId(root, `${field}-error`).textContent = message ?? "";
      fields[field].setAttribute("aria-invalid", String(message !== undefined));
    }
    const success = readProbability(fields.probability.value);
    failure.value =
      success === undefined ? "–" : formatProbability(1 - success);
    if (!reading.ok) {
      results.classList.add("stale");
      answer.textContent =
        "Fix the fields marked above to see the probabilities again.";
      return;
    }
    results.classList.remove("stale");
    const { trials: n, successes: x, probability: p } = reading.inputs;
    const condition = isCondition(conditionField.value)
      ? conditionField.value
      : "exactly";
    const pmf = distribution(n, p);
    const values = probabilitiesOf(pmf, x);

    answer.textContent = `${symbol(condition, x)} = ${formatProbability(values[condition])}, or ${formatPercentage(values[condition])}: the probability of ${words(condition, x)} in ${n} trials.`;

    table.replaceChildren(
      ...CONDITIONS.map((each) => {
        const row = root.createElement("tr");
        row.className = each === condition ? "chosen" : "";
        for (const text of [
          symbol(each, x),
          words(each, x),
          formatProbability(values[each]),
          formatPercentage(values[each]),
        ]) {
          const cell = root.createElement("td");
          cell.textContent = text;
          row.append(cell);
        }
        return row;
      }),
    );

    summary.replaceChildren(
      ...[
        ["Mean n p", mean(n, p)],
        ["Variance n p q", variance(n, p)],
        ["Standard deviation", Math.sqrt(variance(n, p))],
      ].flatMap(([name, value]) => {
        const term = root.createElement("dt");
        term.textContent = String(name);
        const definition = root.createElement("dd");
        definition.textContent = Number(value).toFixed(4);
        return [term, definition];
      }),
    );

    chart.innerHTML = chartSvg(pmf, x, condition);
  };

  for (const field of FIELDS) {
    fields[field].addEventListener("input", () => {
      story.textContent = "";
      update();
    });
  }
  conditionField.addEventListener("change", update);
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    update();
  });

  byId(root, "scenarios").replaceChildren(
    ...SCENARIOS.map((scenario) => {
      const item = root.createElement("li");
      const button = root.createElement("button");
      button.type = "button";
      button.textContent = scenario.title;
      button.addEventListener("click", () => {
        fields.trials.value = String(scenario.trials);
        fields.successes.value = String(scenario.successes);
        fields.probability.value = String(scenario.probability);
        conditionField.value = scenario.condition;
        story.textContent = scenario.story;
        update();
      });
      item.append(button);
      return item;
    }),
  );

  update();
}

if (typeof document !== "undefined") {
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => start(document));
  } else {
    start(document);
  }
}
