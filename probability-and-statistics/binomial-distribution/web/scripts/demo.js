// A scripted session of the web version, in the terminal: it plays each example of the page with the same
// modules the page uses, prints the five probabilities, the mean, the variance and the distribution as a text
// chart, and checks the probability each example asks for against its exact value, computed beforehand with
// rational arithmetic. Then it types wrong values into the form and shows what the page says. It exits with
// status 1 at the first step that fails. --no-color, the NO_COLOR variable or an output that is not a
// terminal turn the colours off.
import {
  CONDITIONS,
  distribution,
  mean,
  probabilitiesOf,
  variance,
} from "../build/js/binomial.js";
import { chartText } from "../build/js/chart.js";
import { readInputs } from "../build/js/inputs.js";
import {
  formatPercentage,
  formatProbability,
  symbol,
  words,
} from "../build/js/report.js";
import { SCENARIOS } from "../build/js/scenarios.js";

const colour =
  !process.argv.includes("--no-color") &&
  !process.env.NO_COLOR &&
  process.stdout.isTTY === true;
const paint = (code) => (text) =>
  colour ? `\u001b[${code}m${text}\u001b[0m` : text;
const bold = paint("1");
const green = paint("32");
const red = paint("31");

// The exact probability each example asks for, as the nearest double, from Fraction and math.comb.
const EXACT = {
  "Sir Pounce and the mugs": 0.02165960309974978,
  "The Sleepy Sloths' goalkeeper": 0.08146,
  "Aunt Zuleica's lottery ticket": 1,
  "Grandpa Olavo's popcorn": 0.0797967836043601,
  "Uncle Pimpão's lucky coin": 0.0008652680424881588,
};

let step = 0;
function fail(message) {
  console.log(red(`   FAILED: ${message}`));
  process.exit(1);
}

for (const scenario of SCENARIOS) {
  step += 1;
  const { trials: n, successes: x, probability: p, condition } = scenario;
  console.log(bold(`== Step ${step}. ${scenario.title}`));
  console.log(`   ${scenario.story}`);
  console.log(
    `   n = ${n}, x = ${x}, p = ${p}, q = ${formatProbability(1 - p)}`,
  );
  console.log();
  const pmf = distribution(n, p);
  const values = probabilitiesOf(pmf, x);
  for (const each of CONDITIONS) {
    const line = `${symbol(each, x).padEnd(12)} ${words(each, x).padEnd(28)} ${formatProbability(values[each]).padStart(10)} ${formatPercentage(values[each]).padStart(8)}`;
    console.log(each === condition ? bold(`-> ${line}`) : `   ${line}`);
  }
  console.log(
    `   mean ${mean(n, p).toFixed(4)}, variance ${variance(n, p).toFixed(4)}, standard deviation ${Math.sqrt(variance(n, p)).toFixed(4)}`,
  );
  console.log();
  for (const line of chartText(pmf, x, condition, 40)) {
    console.log(`   ${line}`);
  }
  console.log();
  const want = EXACT[scenario.title];
  const got = values[condition];
  if (Math.abs(got - want) > 1e-10 * Math.abs(want)) {
    fail(`${symbol(condition, x)} is ${got}, and its exact value is ${want}`);
  }
  console.log(
    green(
      `   ${symbol(condition, x)} matches its exact value to ten significant digits; # marks the bars it adds up.`,
    ),
  );
  console.log();
}

step += 1;
console.log(bold(`== Step ${step}. Wrong values in the form`));
const typed = { trials: "1001", successes: "two", probability: "1.5" };
console.log(
  `   n = "${typed.trials}", x = "${typed.successes}", p = "${typed.probability}"`,
);
const reading = readInputs(typed);
if (reading.ok) {
  fail("the form accepted values it should reject");
}
for (const field of ["trials", "successes", "probability"]) {
  if (reading.errors[field] === undefined) {
    fail(`the field ${field} has no message`);
  }
  console.log(`   ${field.padEnd(12)} ${reading.errors[field]}`);
}
console.log(green("   Each field says what to type instead."));
console.log();
console.log(bold(`All ${step} steps passed.`));
