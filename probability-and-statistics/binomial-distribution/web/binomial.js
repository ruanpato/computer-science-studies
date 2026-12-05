"use strict";
(() => {
// binomial.js
// The binomial distribution: the probability of each number of successes in n independent trials, and the
// five probabilities around a number of successes x that the calculator shows.
/** The largest number of trials the calculator accepts. */
const MAX_TRIALS = 1000;
const CONDITIONS = [
    "exactly",
    "atMost",
    "below",
    "atLeast",
    "above",
];
/** ln(k!) for k from 0 to n, as running sums of ln(i). */
function logFactorials(n) {
    const table = [0];
    for (let i = 1; i <= n; i++) {
        table.push(table[i - 1] + Math.log(i));
    }
    return table;
}
/**
 * P(X = k) for every k from 0 to n, with probability of success p. Each term is computed as the
 * exponential of its logarithm, ln C(n, k) + k ln p + (n - k) ln(1 - p), so that neither the binomial
 * coefficient nor the powers overflow or underflow on their own when n is large.
 */
function distribution(n, p) {
    if (p === 0 || p === 1) {
        const certain = p === 0 ? 0 : n;
        return Array.from({ length: n + 1 }, (_, k) => (k === certain ? 1 : 0));
    }
    const logFactorial = logFactorials(n);
    const logSuccess = Math.log(p);
    const logFailure = Math.log1p(-p);
    return Array.from({ length: n + 1 }, (_, k) => Math.exp(logFactorial[n] -
        logFactorial[k] -
        logFactorial[n - k] +
        k * logSuccess +
        (n - k) * logFailure));
}
/** Whether a number of successes k is counted by the condition around x. */
function counts(condition, x, k) {
    switch (condition) {
        case "exactly":
            return k === x;
        case "atMost":
            return k <= x;
        case "below":
            return k < x;
        case "atLeast":
            return k >= x;
        case "above":
            return k > x;
    }
}
/** The five probabilities around x, each the sum of the terms of the distribution it counts. */
function probabilitiesOf(pmf, x) {
    const sum = (condition) => pmf.reduce((total, term, k) => (counts(condition, x, k) ? total + term : total), 0);
    return {
        exactly: pmf[x] ?? 0,
        atMost: sum("atMost"),
        below: sum("below"),
        atLeast: sum("atLeast"),
        above: sum("above"),
    };
}
/** The five probabilities around x for n trials with probability of success p. */
function probabilities(n, x, p) {
    return probabilitiesOf(distribution(n, p), x);
}
/** The mean n p of the number of successes. */
function mean(n, p) {
    return n * p;
}
/** The variance n p (1 - p) of the number of successes. */
function variance(n, p) {
    return n * p * (1 - p);
}

// report.js
/** Six decimals, as the programs in C and Fortran print; scientific notation below one in a million. */
function formatProbability(value) {
    if (value === 0 || value === 1) {
        return String(value);
    }
    return value < 1e-6 ? value.toExponential(3) : value.toFixed(6);
}
/** Two decimals of a percentage; a value above 0 that would show as 0.00% shows as "< 0.01%". */
function formatPercentage(value) {
    if (value > 0 && value < 0.00005) {
        return "< 0.01%";
    }
    if (value < 1 && value > 0.99995) {
        return "> 99.99%";
    }
    return `${(value * 100).toFixed(2)}%`;
}
const SYMBOLS = {
    exactly: "=",
    atMost: "≤",
    below: "<",
    atLeast: "≥",
    above: ">",
};
const WORDS = {
    exactly: "exactly",
    atMost: "at most",
    below: "fewer than",
    atLeast: "at least",
    above: "more than",
};
/** The probability in symbols, such as "P(X ≤ 13)". */
function symbol(condition, x) {
    return `P(X ${SYMBOLS[condition]} ${x})`;
}
/** The successes a probability counts, in words, such as "at most 13 successes". */
function words(condition, x) {
    return `${WORDS[condition]} ${x} ${x === 1 ? "success" : "successes"}`;
}

// inputs.js
// Reads the three fields of the calculator, n, x and p, from the text typed in them, and says what to type
// instead when a field cannot be used.
const WHOLE = /^\d+$/;
// A decimal with a point or a comma, such as 0.42, 0,42 or .5, or a percentage such as 42%.
const DECIMAL = /^(\d+([.,]\d*)?|[.,]\d+)$/;
const PERCENTAGE = /^(\d+([.,]\d*)?|[.,]\d+)\s*%$/;
/** The probability written in the text, or undefined when the text is not a number in [0, 1]. */
function readProbability(text) {
    const clean = text.trim();
    let value;
    if (DECIMAL.test(clean)) {
        value = Number(clean.replace(",", "."));
    }
    else if (PERCENTAGE.test(clean)) {
        value = Number(clean.replace(",", ".").replace("%", "").trim()) / 100;
    }
    else {
        return undefined;
    }
    return value >= 0 && value <= 1 ? value : undefined;
}
/** The whole number written in the text, or undefined when it is not one from low to high. */
function readWhole(text, low, high) {
    const clean = text.trim();
    if (!WHOLE.test(clean)) {
        return undefined;
    }
    const value = Number(clean);
    return value >= low && value <= high ? value : undefined;
}
/** The inputs written in the three fields, or a message for each field that cannot be used. */
function readInputs(text) {
    const errors = {};
    const trials = readWhole(text.trials, 1, MAX_TRIALS);
    if (trials === undefined) {
        errors.trials = `Type a whole number of trials from 1 to ${MAX_TRIALS}.`;
    }
    const successes = readWhole(text.successes, 0, trials ?? MAX_TRIALS);
    if (successes === undefined) {
        errors.successes =
            trials === undefined
                ? "Type a whole number of successes, from 0 to the number of trials."
                : `Type a whole number of successes from 0 to ${trials}, the number of trials.`;
    }
    const probability = readProbability(text.probability);
    if (probability === undefined) {
        errors.probability =
            "Type a probability from 0 to 1, such as 0.42, 0,42 or 42%.";
    }
    if (trials === undefined ||
        successes === undefined ||
        probability === undefined) {
        return { ok: false, errors };
    }
    return { ok: true, inputs: { trials, successes, probability } };
}

// chart.js
// The distribution as a bar chart: an SVG for the page and lines of text for the demo. The bars that the
// chosen probability counts are marked.
/**
 * The numbers of successes worth drawing: from the first to the last whose probability is at least the
 * given share of the largest one, widened to include x. For a large n the rest are too small to see.
 */
function visibleRange(pmf, x, share) {
    const largest = Math.max(...pmf);
    const shown = pmf
        .map((term, k) => (term >= largest * share ? k : -1))
        .filter((k) => k >= 0);
    return {
        first: Math.min(shown[0], x),
        last: Math.max(shown[shown.length - 1], x),
    };
}
/** A step for the labels of the horizontal axis that leaves at most ten of them. */
function tickStep(span) {
    for (const step of [1, 2, 5, 10, 20, 50, 100, 200, 500]) {
        if (span / step <= 10) {
            return step;
        }
    }
    return 1000;
}
const WIDTH = 640;
const HEIGHT = 280;
const LEFT = 56;
const RIGHT = 12;
const TOP = 16;
const BOTTOM = 40;
/** The distribution as an SVG bar chart, with the bars that the condition around x counts marked. */
function chartSvg(pmf, x, condition) {
    const { first, last } = visibleRange(pmf, x, 1e-4);
    const largest = Math.max(...pmf.slice(first, last + 1));
    const plotWidth = WIDTH - LEFT - RIGHT;
    const plotHeight = HEIGHT - TOP - BOTTOM;
    const band = plotWidth / (last - first + 1);
    const barWidth = Math.max(band * 0.8, 0.5);
    const xOf = (k) => LEFT + (k - first) * band + band / 2;
    const yOf = (value) => TOP + plotHeight - (value / largest) * plotHeight;
    const round = (value) => value.toFixed(2);
    const parts = [];
    for (const fraction of [0, 0.5, 1]) {
        const y = round(yOf(largest * fraction));
        parts.push(`<line class="grid" x1="${LEFT}" x2="${WIDTH - RIGHT}" y1="${y}" y2="${y}"/>`, `<text class="label" x="${LEFT - 6}" y="${y}" text-anchor="end" dominant-baseline="middle">${fraction === 0 ? "0" : (largest * fraction).toPrecision(2)}</text>`);
    }
    for (let k = first; k <= last; k++) {
        const top = yOf(pmf[k]);
        const kind = counts(condition, x, k) ? "bar counted" : "bar";
        parts.push(`<rect class="${kind}" x="${round(xOf(k) - barWidth / 2)}" y="${round(top)}" width="${round(barWidth)}" height="${round(TOP + plotHeight - top)}"><title>${k}: ${formatProbability(pmf[k])}</title></rect>`);
    }
    const step = tickStep(last - first);
    const ticks = new Set([x]);
    for (let k = Math.ceil(first / step) * step; k <= last; k += step) {
        if (Math.abs(k - x) * band >= 24) {
            ticks.add(k);
        }
    }
    for (const k of [...ticks].sort((a, b) => a - b)) {
        const kind = k === x ? "label chosen" : "label";
        parts.push(`<text class="${kind}" x="${round(xOf(k))}" y="${HEIGHT - BOTTOM + 16}" text-anchor="middle">${k}</text>`);
    }
    parts.push(`<text class="label" x="${LEFT + plotWidth / 2}" y="${HEIGHT - 6}" text-anchor="middle">number of successes k</text>`);
    const description = `The probability of each number of successes from ${first} to ${last}; the bars of ${symbol(condition, x)} are marked.`;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${WIDTH} ${HEIGHT}" role="img" aria-label="${description}">${parts.join("")}</svg>`;
}
/**
 * The distribution as at most maxLines lines of text, each with a bar as long as its probability allows in
 * the given width: # when the condition around x counts it, - when it does not. When there are more numbers
 * of successes than lines, each line adds up a group of them, with one group starting at x, and a group
 * the condition counts only in part gets +.
 */
function chartText(pmf, x, condition, width, maxLines = 30) {
    const { first, last } = visibleRange(pmf, x, 0.01);
    const size = Math.ceil((last - first + 1) / maxLines);
    const start = x - Math.ceil((x - first) / size) * size;
    const groups = [];
    for (let from = start; from <= last; from += size) {
        const ks = [];
        for (let k = Math.max(from, first); k <= Math.min(from + size - 1, last); k++) {
            ks.push(k);
        }
        const counted = ks.filter((k) => counts(condition, x, k)).length;
        groups.push({
            from: ks[0],
            to: ks[ks.length - 1],
            total: ks.reduce((sum, k) => sum + pmf[k], 0),
            mark: counted === 0 ? "-" : counted === ks.length ? "#" : "+",
        });
    }
    const largest = Math.max(...groups.map((group) => group.total));
    const label = (group) => group.from === group.to ? String(group.from) : `${group.from}-${group.to}`;
    const labelWidth = Math.max(...groups.map((group) => label(group).length));
    return groups.map((group) => {
        const bar = group.mark.repeat(Math.round((group.total / largest) * width));
        return `${label(group).padStart(labelWidth)} | ${bar.padEnd(width)} ${formatProbability(group.total)}`;
    });
}

// scenarios.js
const SCENARIOS = [
    {
        title: "Sir Pounce and the mugs",
        story: "Sir Pounce, the office cat, knocks a mug off the desk on 42% of his walks across it. He crosses it 20 times a day: how likely are exactly 13 broken mugs?",
        trials: 20,
        successes: 13,
        probability: 0.42,
        condition: "exactly",
    },
    {
        title: "The Sleepy Sloths' goalkeeper",
        story: "The goalkeeper of the Sleepy Sloths Football Club stops one penalty in ten. In a shoot-out of five penalties, how likely is it that she stops at least two?",
        trials: 5,
        successes: 2,
        probability: 0.1,
        condition: "atLeast",
    },
    {
        title: "Aunt Zuleica's lottery ticket",
        story: "Aunt Zuleica's lottery ticket wins nothing, ever: p = 0. In 7 draws, no win at all is certain.",
        trials: 7,
        successes: 0,
        probability: 0,
        condition: "exactly",
    },
    {
        title: "Grandpa Olavo's popcorn",
        story: "Grandpa Olavo's popcorn machine pops 97% of the kernels. In a bag of 500 kernels, how likely are more than 20 duds, that is, fewer than 480 popped kernels?",
        trials: 500,
        successes: 480,
        probability: 0.97,
        condition: "below",
    },
    {
        title: "Uncle Pimpão's lucky coin",
        story: "Uncle Pimpão tosses a fair coin 1000 times and swears it showed heads at least 550 times. How likely is that from a fair coin?",
        trials: 1000,
        successes: 550,
        probability: 0.5,
        condition: "atLeast",
    },
];

// page.js
// Connects the calculator to public/index.html: reads the form on every change, writes the five
// probabilities, the mean and the variance, and draws the distribution.
const FIELDS = ["trials", "successes", "probability"];
function byId(root, id) {
    const found = root.getElementById(id);
    if (found === null) {
        throw new Error(`public/index.html has no element with the id "${id}"`);
    }
    return found;
}
function isCondition(value) {
    return CONDITIONS.includes(value);
}
function start(root) {
    const form = byId(root, "calculator");
    const fields = {
        trials: byId(root, "trials"),
        successes: byId(root, "successes"),
        probability: byId(root, "probability"),
    };
    const conditionField = byId(root, "condition");
    const failure = byId(root, "failure");
    const results = byId(root, "results");
    const answer = byId(root, "answer");
    const table = byId(root, "probabilities");
    const summary = byId(root, "summary");
    const chart = byId(root, "chart");
    const story = byId(root, "story");
    const update = () => {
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
        table.replaceChildren(...CONDITIONS.map((each) => {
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
        }));
        summary.replaceChildren(...[
            ["Mean n p", mean(n, p)],
            ["Variance n p q", variance(n, p)],
            ["Standard deviation", Math.sqrt(variance(n, p))],
        ].flatMap(([name, value]) => {
            const term = root.createElement("dt");
            term.textContent = String(name);
            const definition = root.createElement("dd");
            definition.textContent = Number(value).toFixed(4);
            return [term, definition];
        }));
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
    byId(root, "scenarios").replaceChildren(...SCENARIOS.map((scenario) => {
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
    }));
    update();
}
if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", () => start(document));
    }
    else {
        start(document);
    }
}
})();
