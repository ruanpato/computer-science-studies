// What the tests and the demonstration share: the four pages, opened from the disk in Chromium, and the questions that they
// ask about a page. The browser is driven by the class Page of the automata visualiser, which adds no package.
import { readFileSync } from "node:fs";
import { Page } from "../../../theory-of-computation/automata-visualiser/tests/browser.js";

export const PAGES = [
  "home.html",
  "log-in.html",
  "sign-up.html",
  "sign-up-log-in.html",
];

/** A phone, a tablet and a desktop, and the narrowest screen that WCAG 2.2 asks about (1.4.10, Reflow). */
export const WIDTHS = [320, 360, 768, 1280];

export const source = (name) =>
  readFileSync(new URL(`../${name}`, import.meta.url), "utf8");

export const address = (name) => new URL(`../${name}`, import.meta.url).href;

/** Opens Chromium on an empty page that has the class that the first visit of Page waits for. */
export const openBrowser = () =>
  Page.open("data:text/html,<html class='ready'>");

/** Opens one of the pages, from the disk. */
export async function visit(page, name) {
  page.requests.clear();
  page.messages.length = 0;
  const url = address(name);
  await page.send("Page.navigate", { url });
  await page.until(
    (wanted) => location.href === wanted && document.readyState === "complete",
    url,
  );
}

/** The role, the name and the description that the browser gives to a screen reader, for each control. */
export async function controls(page) {
  const { nodes } = await page.send("Accessibility.getFullAXTree");
  const roles = ["link", "button", "textbox", "searchbox"];
  return nodes
    .filter((node) => !node.ignored && roles.includes(node.role?.value))
    .map((node) => ({
      role: node.role.value,
      name: node.name?.value ?? "",
      description: node.description?.value ?? "",
    }));
}

/** The relative luminance of a colour of three numbers from 0 to 255, as WCAG 2.2 defines it. */
export function luminance(colour) {
  const [red, green, blue] = colour.map((value) => {
    const part = value / 255;
    return part <= 0.04045 ? part / 12.92 : ((part + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

/** The contrast between two colours, from 1 to 21. */
export function contrast(one, other) {
  const [light, dark] = [luminance(one), luminance(other)].sort(
    (a, b) => b - a,
  );
  return (light + 0.05) / (dark + 0.05);
}

/**
 * Every pair of colours that the page shows, as { what, one, other, least }: each text with what is behind it, which asks
 * for 4.5, and the border of each field and the outline of the focus with what is next to them, which ask for 3.
 */
export function colourPairs(page) {
  return page.run(() => {
    const numbers = (colour) => {
      const found = /^rgb\((\d+), (\d+), (\d+)\)$/.exec(colour);
      return found && found.slice(1).map(Number);
    };
    const behind = (element) => {
      for (let each = element; each; each = each.parentElement) {
        const colour = numbers(getComputedStyle(each).backgroundColor);
        if (colour) {
          return colour;
        }
      }
      return [255, 255, 255];
    };
    const label = (element) =>
      `${element.tagName.toLowerCase()}${element.id ? `#${element.id}` : ""}`;
    const pairs = [];
    const texts = document.createTreeWalker(document.body, 4);
    while (texts.nextNode()) {
      const text = texts.currentNode.textContent.trim();
      const element = texts.currentNode.parentElement;
      if (text && element.checkVisibility()) {
        pairs.push({
          what: `"${text.slice(0, 30)}" in ${label(element)}`,
          one: numbers(getComputedStyle(element).color),
          other: behind(element),
          least: 4.5,
        });
      }
    }
    for (const field of document.querySelectorAll("input")) {
      if (!field.checkVisibility()) {
        continue;
      }
      const style = getComputedStyle(field);
      pairs.push({
        what: `what is typed in ${label(field)}`,
        one: numbers(style.color),
        other: numbers(style.backgroundColor),
        least: 4.5,
      });
      pairs.push({
        what: `the border of ${label(field)}`,
        one: numbers(style.borderBottomColor),
        other: behind(field.parentElement),
        least: 3,
      });
    }
    const focused = document.activeElement;
    if (focused !== document.body) {
      const style = getComputedStyle(focused);
      if (style.outlineStyle !== "none") {
        pairs.push({
          what: `the outline of ${label(focused)}`,
          one: numbers(style.outlineColor),
          other: behind(focused.parentElement),
          least: 3,
        });
      }
    }
    return pairs;
  });
}
