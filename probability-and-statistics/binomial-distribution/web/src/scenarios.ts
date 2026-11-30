// Invented stories that fill the form with one click on the page, and that the demo plays one by one.
import type { Condition } from "./binomial.js";

export interface Scenario {
  title: string;
  story: string;
  trials: number;
  successes: number;
  probability: number;
  condition: Condition;
}

export const SCENARIOS: readonly Scenario[] = [
  {
    title: "Sir Pounce and the mugs",
    story:
      "Sir Pounce, the office cat, knocks a mug off the desk on 42% of his walks across it. He crosses it 20 times a day: how likely are exactly 13 broken mugs?",
    trials: 20,
    successes: 13,
    probability: 0.42,
    condition: "exactly",
  },
  {
    title: "The Sleepy Sloths' goalkeeper",
    story:
      "The goalkeeper of the Sleepy Sloths Football Club stops one penalty in ten. In a shoot-out of five penalties, how likely is it that she stops at least two?",
    trials: 5,
    successes: 2,
    probability: 0.1,
    condition: "atLeast",
  },
  {
    title: "Aunt Zuleica's lottery ticket",
    story:
      "Aunt Zuleica's lottery ticket wins nothing, ever: p = 0. In 7 draws, no win at all is certain.",
    trials: 7,
    successes: 0,
    probability: 0,
    condition: "exactly",
  },
  {
    title: "Grandpa Olavo's popcorn",
    story:
      "Grandpa Olavo's popcorn machine pops 97% of the kernels. In a bag of 500 kernels, how likely are more than 20 duds, that is, fewer than 480 popped kernels?",
    trials: 500,
    successes: 480,
    probability: 0.97,
    condition: "below",
  },
  {
    title: "Uncle Pimpão's lucky coin",
    story:
      "Uncle Pimpão tosses a fair coin 1000 times and swears it showed heads at least 550 times. How likely is that from a fair coin?",
    trials: 1000,
    successes: 550,
    probability: 0.5,
    condition: "atLeast",
  },
];
