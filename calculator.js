function add(a, b) {
  return a + b;
}

function subtract(a, b) {
  return a - b;
}

function multiply(a, b) {
  return a * b;
}

function divide(a, b) {
  if (b === 0) {
    return "Cannot divide by zero";
  }

  return a / b;
}

function calculate(a, b, operation) {
  if (operation === "add") {
    return add(a, b);
  }

  if (operation === "subtract") {
    return subtract(a, b);
  }

  if (operation === "multiply") {
    return multiply(a, b);
  }

  if (operation === "divide") {
    return divide(a, b);
  }

  return "Unknown operation";
}

module.exports = {
  add,
  subtract,
  multiply,
  divide,
  calculate,
};
