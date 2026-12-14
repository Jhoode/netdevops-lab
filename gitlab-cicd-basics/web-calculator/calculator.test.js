// Tests for calculator.js, using Node.js's built-in test runner (no installs needed).
const test = require("node:test");
const assert = require("node:assert");
const { add, subtract, multiply, divide, power } = require("./calculator.js");

test("add", () => {
  assert.strictEqual(add(2, 3), 5);
});

test("subtract", () => {
  assert.strictEqual(subtract(10, 4), 6);
});

test("multiply", () => {
  assert.strictEqual(multiply(3, 4), 12);
});

test("divide", () => {
  assert.strictEqual(divide(10, 2), 5);
});

test("divide by zero throws an error", () => {
  assert.throws(() => divide(5, 0));
});

test("power", () => {
  assert.strictEqual(power(2, 3), 8);
});
