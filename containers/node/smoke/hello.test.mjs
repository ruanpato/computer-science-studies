import { test } from "node:test";
import assert from "node:assert/strict";
import { greeting } from "./hello.mjs";

test("greets by name", () => {
  assert.equal(greeting("Ada"), "hello from Ada");
});
