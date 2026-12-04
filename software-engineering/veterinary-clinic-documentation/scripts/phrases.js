// The sentences that the test cases are written with, in English and in Portuguese. A sentence is a template: each {name} is
// a value, between backticks or quotation marks. What a case says to a person is what the runner does, so there is one kind
// of sentence for each thing that can be done or checked, and no other sentence is accepted.
export const LANGUAGES = ["en", "pt"];

const PHRASES = [
  // Actions
  ["open", "Open `{page}`.", "Abra `{page}`."],
  [
    "fill",
    'Fill in "{field}" with `{value}`.',
    'Preencha "{field}" com `{value}`.',
  ],
  ["press", 'Press the button "{name}".', 'Aperte o botão "{name}".'],
  ["follow", 'Follow the link "{name}".', 'Siga o link "{name}".'],
  ["logIn", "Log in as `{email}`.", "Entre como `{email}`."],
  [
    "register",
    "Register `{name}`, with the CPF `{cpf}`, the e-mail `{email}` and the passwords `{password}` and `{again}`.",
    "Cadastre `{name}`, com o CPF `{cpf}`, o e-mail `{email}` e as senhas `{password}` e `{again}`.",
  ],
  [
    "post",
    "Post `{field}={value}` to `{page}`.",
    "Envie `{field}={value}` para `{page}`.",
  ],
  ["query", "Run in the database: `{sql}`", "Rode no banco: `{sql}`"],
  [
    "keepCookie",
    "Copy the value of the cookie `{cookie}`.",
    "Copie o valor do cookie `{cookie}`.",
  ],
  // Checks
  [
    "isPage",
    'The page `{page}` opens, with the title "{title}".',
    'Abre a página `{page}`, com o título "{title}".',
  ],
  ["isAddress", "The page `{page}` opens.", "Abre a página `{page}`."],
  ["shows", 'The page shows "{text}".', 'A página mostra "{text}".'],
  [
    "doesNotShow",
    'The page does not show "{text}".',
    'A página não mostra "{text}".',
  ],
  [
    "column",
    'The column "{column}" of the table shows `{values}`.',
    'A coluna "{column}" da tabela mostra `{values}`.',
  ],
  [
    "fieldHas",
    'The field "{field}" has `{value}`.',
    'O campo "{field}" tem `{value}`.',
  ],
  [
    "fieldIsEmpty",
    'The field "{field}" is empty.',
    'O campo "{field}" está vazio.',
  ],
  ["answers", "The database answers `{rows}`.", "O banco responde `{rows}`."],
  ["refuses", "The database refuses it.", "O banco recusa."],
  [
    "cookieChanged",
    "The value of the cookie `{cookie}` is another one.",
    "O valor do cookie `{cookie}` é outro.",
  ],
  [
    "language",
    "The page declares the language `{language}`.",
    "A página declara o idioma `{language}`.",
  ],
  [
    "images",
    "Every image of the page loads.",
    "Toda imagem da página carrega.",
  ],
  [
    "labels",
    "Every field is tied to its label.",
    "Todo campo está ligado ao seu rótulo.",
  ],
];
const FIRST_CHECK = PHRASES.findIndex(([kind]) => kind === "isPage");

const escaped = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/** The regular expression of a template: a value goes up to the mark that closes it. */
function pattern(template) {
  const parts = template.split(/([`"=]?)\{(\w+)\}([`"=])/);
  let text = "^";
  for (let i = 0; i < parts.length; i += 4) {
    text += escaped(parts[i]);
    if (i + 3 < parts.length) {
      const [open, name, close] = parts.slice(i + 1, i + 4);
      text += `${escaped(open)}(?<${name}>[^${close}]+)${escaped(close)}`;
    }
  }
  return new RegExp(`${text}$`);
}

const READERS = PHRASES.map(([kind, en, pt], index) => ({
  kind,
  check: index >= FIRST_CHECK,
  en: pattern(en),
  pt: pattern(pt),
}));

/** Reads a sentence as { kind, check, values }, or returns null when it is none of them. */
export function readPhrase(sentence, language) {
  for (const reader of READERS) {
    const found = reader[language].exec(sentence);
    if (found) {
      const { kind, check } = reader;
      return { kind, check, values: { ...found.groups } };
    }
  }
  return null;
}

/** The templates of one language, for the messages of error and for the test plan. */
export const templates = (language) =>
  PHRASES.map((each) => each[1 + LANGUAGES.indexOf(language)]);
