// What the four pages promise, checked in Chromium: the structure, the layout at each width, the colours, the forms and the
// keyboard. Each test says in a sentence what it shows.
import assert from "node:assert/strict";
import { after, before, beforeEach, test } from "node:test";
import {
  PAGES,
  WIDTHS,
  colourPairs,
  contrast,
  controls,
  openBrowser,
  source,
  visit,
} from "./site.js";

const FORMS = [
  ["log-in.html", "#log-in"],
  ["sign-up.html", "#sign-up"],
  ["sign-up-log-in.html", "#sign-up"],
  ["sign-up-log-in.html", "#log-in"],
];
// Invented; no one has a CPF of eleven zeros.
const ANSWERS = {
  "sign-up-name": "Capivara da Silva",
  "sign-up-cpf": "000.000.000-00",
  "sign-up-email": "capivara@example.com",
  "sign-up-password": "oito e mais",
  "log-in-email": "capivara@example.com",
  "log-in-password": "oito e mais",
  "search-postcode": "00000-000",
};

const answersOf = (ids) =>
  Object.fromEntries(ids.map((id) => [id, ANSWERS[id]]));

let page;
before(async () => {
  page = await openBrowser();
});
after(() => page?.close());
beforeEach(async () => {
  await page.prefer({});
  await page.resize(1280, 800);
});

const focus = (selector) =>
  page.run((query) => document.querySelector(query).focus(), selector);
const focused = () => page.run(() => document.activeElement.id);
const fill = async (prefix, answers) => {
  for (const [id, text] of Object.entries(answers)) {
    if (`#${id}`.startsWith(prefix)) {
      await focus(`#${id}`);
      await page.run(() => document.activeElement.select());
      await page.write(text);
    }
  }
};
const press = async (key, times = 1) => {
  for (let i = 0; i < times; i += 1) {
    await page.press(key);
  }
};
const visible = (selector) =>
  page.run(
    (query) =>
      [...document.querySelectorAll(query)].map((each) =>
        each.checkVisibility(),
      ),
    selector,
  );

// ---- Structure ----

test("each page has one header, one main and one footer, the same menu, and headings that skip no level", async () => {
  const titles = new Set();
  const frames = new Set();
  for (const name of PAGES) {
    await visit(page, name);
    const found = await page.run(() => {
      const count = (query) => document.querySelectorAll(query).length;
      return {
        lang: document.documentElement.lang,
        title: document.title,
        landmarks: ["header", "main", "footer", "nav", "h1"].map(count),
        levels: [...document.querySelectorAll("h1, h2, h3, h4, h5, h6")].map(
          (each) => Number(each.tagName[1]),
        ),
        current: [...document.querySelectorAll("[aria-current=page]")].map(
          (each) => each.getAttribute("href"),
        ),
        frame: ["nav", "footer", ".brand"]
          .map((query) => document.querySelector(query).innerText)
          .join("\n"),
        images: [...document.images].map((each) => each.naturalWidth > 0),
      };
    });
    assert.equal(found.lang, "pt-BR", name);
    assert.deepEqual(found.landmarks, [1, 1, 1, 1, 1], name);
    assert.equal(found.levels[0], 1, name);
    found.levels.reduce((last, level) => {
      assert.ok(level <= last + 1, `${name}: h${level} after h${last}`);
      return level;
    });
    const inMenu = name !== "sign-up-log-in.html";
    assert.deepEqual(found.current, inMenu ? [name] : [], name);
    assert.ok(found.images.every(Boolean), `${name}: every image loads`);
    titles.add(found.title);
    frames.add(found.frame);
  }
  assert.equal(titles.size, PAGES.length, "each page has its own title");
  assert.equal(frames.size, 1, "the header and the footer are the same");
});

test("every page can be reached from the home page by links alone", async () => {
  const seen = new Set(["home.html"]);
  for (const name of seen) {
    for (const [, href] of source(name).matchAll(/href="([\w-]+\.html)"/g)) {
      seen.add(href);
    }
  }
  assert.deepEqual([...seen].sort(), [...PAGES].sort());
});

test("the pages have no script, and no form has an address or a method that sends", () => {
  for (const name of PAGES) {
    const html = source(name);
    assert.doesNotMatch(html, /<script|\son\w+=|javascript:/i, name);
    assert.doesNotMatch(html, /\s(form)?action=|formmethod=/i, name);
    for (const [form] of html.matchAll(/<form[^>]*>/g)) {
      assert.match(form, /method="dialog"/, name);
    }
  }
});

// ---- Layout ----

test("from 320 to 1280 pixels, also with the errors on the screen, nothing is wider than the page or cut", async () => {
  for (const width of WIDTHS) {
    await page.resize(width, 800);
    for (const name of PAGES) {
      await visit(page, name);
      for (const errors of [false, true]) {
        if (errors) {
          await page.run(() => {
            document
              .querySelectorAll("form")
              .forEach((form) => form.requestSubmit());
          });
        }
        const wide = await page.run(() =>
          [document.documentElement, ...document.body.querySelectorAll("*")]
            .filter((each) => !each.matches(".skip-link"))
            .filter((each) => {
              const box = each.getBoundingClientRect();
              const cut =
                each.tagName !== "INPUT" &&
                each.clientWidth > 0 &&
                each.scrollWidth > each.clientWidth;
              return cut || box.left < 0 || box.right > window.innerWidth;
            })
            .map((each) => `${each.tagName} ${each.className}`),
        );
        assert.deepEqual(wide, [], `${name} at ${width} pixels`);
      }
    }
  }
});

test("the two forms are one under the other on a phone and a tablet, and side by side on a desktop", async () => {
  for (const [width, beside] of [
    [360, false],
    [768, false],
    [1280, true],
  ]) {
    await page.resize(width, 800);
    await visit(page, "sign-up-log-in.html");
    const [first, second] = await page.run(() =>
      [...document.forms].map((each) => {
        const { left, right, top, bottom } = each.getBoundingClientRect();
        return { left, right, top, bottom };
      }),
    );
    if (beside) {
      assert.ok(first.right < second.left && first.top === second.top);
    } else {
      assert.ok(first.bottom < second.top && first.left === second.left);
    }
  }
});

test("each button and field is at least 44 pixels high, and the links of the menu 24, on every width", async () => {
  for (const width of WIDTHS) {
    await page.resize(width, 800);
    for (const name of PAGES) {
      await visit(page, name);
      const small = await page.run(() => {
        const under = (query, least) =>
          [...document.querySelectorAll(query)].filter((each) => {
            const box = each.getBoundingClientRect();
            return box.height < least || box.width < least;
          }).length;
        return [under("input, button", 44), under(".menu a, .brand", 24)];
      });
      assert.deepEqual(small, [0, 0], `${name} at ${width} pixels`);
    }
  }
});

// ---- Colours ----

test("the contrast of black and white is 21, of a colour and itself 1, and #767676 on white is just over 4.5", () => {
  assert.equal(contrast([0, 0, 0], [255, 255, 255]), 21);
  assert.equal(contrast([12, 34, 56], [12, 34, 56]), 1);
  assert.equal(contrast([118, 118, 118], [255, 255, 255]).toFixed(2), "4.54");
  assert.equal(contrast([119, 119, 119], [255, 255, 255]).toFixed(2), "4.48");
});

test("in both schemes, empty, wrong and right, every text has a contrast of 4.5 and every field and outline of 3", async () => {
  const pages = new Set();
  for (const scheme of ["light", "dark"]) {
    await page.prefer({ "prefers-color-scheme": scheme });
    let least = 21;
    for (const name of PAGES) {
      await visit(page, name);
      const check = async (state) => {
        const pairs = await colourPairs(page);
        assert.ok(pairs.length > 10, `${name}, ${state}: pairs of colours`);
        for (const { what, one, other, least: wanted } of pairs) {
          const value = contrast(one, other);
          assert.ok(
            value >= wanted,
            `${name}, ${scheme}, ${state}: ${what} has ${value.toFixed(2)}, and it needs ${wanted}`,
          );
          if (wanted === 4.5) {
            least = Math.min(least, value);
          }
        }
      };
      await check("empty");
      pages.add(
        await page.run(() => getComputedStyle(document.body).backgroundColor),
      );
      await page.run(() => {
        document
          .querySelectorAll("form")
          .forEach((form) => form.requestSubmit());
      });
      await check("wrong");
      const ids = await page.run(() =>
        [...document.querySelectorAll("input")].map((each) => each.id),
      );
      await fill("#", answersOf(ids));
      assert.ok((await visible(".done")).every(Boolean), `${name}: right`);
      await check("right");
      for (const query of ["main a", ".menu a", ".brand", ".button"]) {
        await page.run((selector) => {
          document.querySelector(selector)?.focus({ focusVisible: true });
        }, query);
        await check(`with the focus on ${query}`);
      }
    }
    console.log(
      `the lowest contrast of a text, ${scheme}: ${least.toFixed(2)}`,
    );
  }
  assert.equal(pages.size, 2, "the two schemes have different backgrounds");
});

// ---- Forms ----

test("every control has a name, every field has its help as description, and no two controls of a page are confused", async () => {
  for (const name of PAGES) {
    await visit(page, name);
    const found = await controls(page);
    assert.ok(
      found.every((each) => each.name),
      name,
    );
    const fields = found.filter(({ role }) => role === "textbox");
    const inputs = await page.run(() =>
      [...document.querySelectorAll("input")].map((each) => ({
        label: each.labels[0]?.innerText,
        help: document.getElementById(each.getAttribute("aria-describedby"))
          ?.innerText,
      })),
    );
    assert.deepEqual(
      fields.map((each) => ({ label: each.name, help: each.description })),
      inputs,
      name,
    );
  }
});

test("each field tells the browser what it takes, so that it offers the right keyboard and what it remembers", async () => {
  const kinds = {};
  for (const name of PAGES) {
    await visit(page, name);
    Object.assign(
      kinds,
      await page.run(() =>
        Object.fromEntries(
          [...document.querySelectorAll("input")].map((each) => [
            each.id,
            [each.type, each.inputMode, each.autocomplete, each.required],
          ]),
        ),
      ),
    );
  }
  assert.deepEqual(kinds, {
    "search-postcode": ["text", "numeric", "postal-code", true],
    "sign-up-name": ["text", "", "name", true],
    "sign-up-cpf": ["text", "numeric", "off", true],
    "sign-up-email": ["email", "", "email", true],
    "sign-up-password": ["password", "", "new-password", true],
    "log-in-email": ["email", "", "username", true],
    "log-in-password": ["password", "", "current-password", true],
  });
});

test("the fields take what their help says and refuse the rest", async () => {
  const cases = {
    "home.html": {
      "search-postcode": [
        ["00000-000", "00000000"],
        ["", "0000", "00000_000", "abcde-fgh", "000000000"],
      ],
    },
    "sign-up.html": {
      "sign-up-name": [["Zé"], [""]],
      "sign-up-cpf": [
        ["000.000.000-00", "00000000000"],
        ["", "000.000.000", "000.000.000-0x", "000 000 000 00"],
      ],
      "sign-up-email": [
        ["capivara@example.com"],
        ["", "capivara", "@example.com"],
      ],
      "sign-up-password": [["12345678"], ["", "1234567"]],
    },
  };
  for (const [name, fields] of Object.entries(cases)) {
    await visit(page, name);
    for (const [id, [right, wrong]] of Object.entries(fields)) {
      for (const [texts, valid] of [
        [right, true],
        [wrong, false],
      ]) {
        for (const text of texts) {
          await page.run((field) => {
            const each = document.getElementById(field);
            each.focus();
            each.value = "";
          }, id);
          if (text) {
            await page.write(text);
          }
          const got = await page.run(
            (field) => document.getElementById(field).validity.valid,
            id,
          );
          // A text longer than the field takes is cut as it is typed, and what is left has to be right or wrong by itself.
          assert.equal(got, valid, `${id} with "${text}"`);
        }
      }
    }
  }
});

test("a wrong form shows the error at each field, says it to a screen reader and takes the focus to the first one", async () => {
  for (const [name, prefix] of FORMS) {
    await visit(page, name);
    const help = `[id^=${prefix.slice(1)}] + .help`;
    const errors = () =>
      page.run(
        (query) =>
          [...document.querySelectorAll(query)].map(
            (each) => getComputedStyle(each, "::before").content,
          ),
        help,
      );
    assert.ok(
      (await errors()).every((each) => each === "none"),
      "before",
    );
    await page.run((query) => {
      document
        .querySelector(query)
        .closest("form")
        .querySelector("button")
        .focus();
    }, `${prefix}-email`);
    await press("Enter");
    assert.ok(
      (await errors()).every((each) => each === '"Corrija: "'),
      name,
    );
    const first = prefix === "#sign-up" ? "sign-up-name" : "log-in-email";
    assert.equal(await focused(), first);
    const wrong = (await controls(page)).filter((each) =>
      each.description.startsWith("Corrija: "),
    );
    assert.equal(wrong.length, prefix === "#sign-up" ? 4 : 2, name);
  }
});

test("a right form says that nothing was sent, and nothing is: no request, no new address, no password in the URL", async () => {
  for (const [name, prefix] of [...FORMS, ["home.html", "#search"]]) {
    await visit(page, name);
    const address = await page.run(() => location.href);
    page.requests.clear();
    await fill(prefix, ANSWERS);
    await press("Enter");
    // The answer of a page that went somewhere else would come in the next turns of its event loop.
    await page.run(() => new Promise((done) => window.setTimeout(done, 100)));
    assert.equal(await page.run(() => location.href), address, name);
    assert.deepEqual([...page.requests.values()], [], name);
    assert.ok((await visible(".done")).includes(true), name);
    assert.deepEqual(page.messages, [], name);
  }
});

// ---- Keyboard ----

test("Tab visits every link, field and button in the order of the page, and each shows where the focus is", async () => {
  for (const width of [360, 1280]) {
    await page.resize(width, 800);
    for (const name of PAGES) {
      await visit(page, name);
      const order = await page.run(() => {
        const all = [...document.querySelectorAll("a, input, button")];
        all.forEach((each, index) => (each.dataset.order = index));
        return all.length;
      });
      let top = -1;
      for (let index = 0; index < order; index += 1) {
        await press("Tab");
        // The browser scrolls to what has the focus, in a turn of its own, and the help of a field comes along.
        await page.until(() => {
          const each = document.activeElement;
          const help = each.getAttribute("aria-describedby");
          const last = help ? document.getElementById(help) : each;
          return (
            each.getBoundingClientRect().top >= 0 &&
            last.getBoundingClientRect().bottom <= window.innerHeight
          );
        });
        const here = await page.run(() => {
          const each = document.activeElement;
          const style = getComputedStyle(each);
          const box = each.getBoundingClientRect();
          return {
            order: Number(each.dataset.order),
            outline: `${style.outlineStyle} ${style.outlineWidth}`,
            halo: style.boxShadow !== "none",
            top: box.top + window.scrollY,
            skip: each.matches(".skip-link"),
          };
        });
        const what = `${name} at ${width}, stop ${index}`;
        assert.equal(here.order, index, what);
        assert.deepEqual([here.outline, here.halo], ["solid 3px", true], what);
        if (width === 360 && !here.skip) {
          assert.ok(here.top >= top - 12, `${what}: not above the one before`);
          top = here.top;
        }
      }
    }
  }
});

test("the first Tab and Enter skip the header, and the next Tab is in the content", async () => {
  for (const name of PAGES) {
    await visit(page, name);
    await press("Tab");
    assert.equal(
      await page.run(() => document.activeElement.innerText),
      "Ir para o conteúdo",
    );
    await press("Enter");
    assert.equal(await focused(), "content");
    await press("Tab");
    assert.ok(
      await page.run(() => document.activeElement.closest("main") !== null),
      name,
    );
  }
});

test("with the keyboard alone, someone goes from the home page to the log-in, gets the e-mail wrong, fixes it and finishes", async () => {
  await visit(page, "home.html");
  await press("Tab", 6); // the skip link, the brand, the field, its button, "Início" and "Entrar"
  assert.equal(
    await page.run(() => document.activeElement.innerText),
    "Entrar",
  );
  await press("Enter");
  await page.until(
    () =>
      location.href.endsWith("log-in.html") &&
      document.readyState === "complete",
  );
  await press("Tab", 6); // the skip link, the brand, the three links and the first field
  assert.equal(await focused(), "log-in-email");
  await page.write("capivara");
  await press("Tab");
  await page.write("oito e mais");
  await press("Enter");
  assert.equal(await focused(), "log-in-email", "back to the wrong field");
  assert.deepEqual(await visible(".done"), [false]);
  await press("End");
  await page.write("@example.com");
  await press("Enter");
  assert.deepEqual(await visible(".done"), [true]);
});

// ---- Paper ----

test("on paper there are black texts on white, a line for each field, and no menu, button or message", async () => {
  await page.prefer({ "prefers-color-scheme": "dark" });
  await page.send("Emulation.setEmulatedMedia", {
    media: "print",
    features: [{ name: "prefers-color-scheme", value: "dark" }],
  });
  for (const name of PAGES) {
    await visit(page, name);
    const gone = await visible(
      ".skip-link, .menu, .search, .note, .button, .done, .other-way",
    );
    assert.ok(!gone.includes(true), name);
    const pairs = await colourPairs(page);
    assert.ok(
      pairs.every(({ one }) => one.every((part) => part === 0)),
      name,
    );
    assert.ok(
      pairs.every(({ other }) => other.every((part) => part === 255)),
      name,
    );
    const lines = await page.run(() =>
      [...document.querySelectorAll("main input")].map(
        (each) => getComputedStyle(each).borderWidth,
      ),
    );
    assert.ok(
      lines.every((each) => each === "0px 0px 1px"),
      name,
    );
  }
  await page.send("Emulation.setEmulatedMedia", { media: "", features: [] });
});
