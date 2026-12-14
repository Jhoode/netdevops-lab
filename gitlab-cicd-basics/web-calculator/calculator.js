// The calculator's math. Used by the web page AND by the tests.

function add(a, b) {
  return a + b;
}

function subtract(a, b) {
  return a - b;
}

function multiply(a, b) {
  return a * b;
}

function power(a, b) {
  return a ** b;
}

function divide(a, b) {
  if (b === 0) {
    throw new Error("Cannot divide by zero");
  }
  return a / b;
}

// Lets the test file (run by Node.js) use these functions.
// In the browser this block is skipped.
if (typeof module !== "undefined") {
  module.exports = { add, subtract, multiply, divide, power };
}
