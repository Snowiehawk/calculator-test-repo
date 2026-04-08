const calculator = require("./calculator");

const firstNumber = 12;
const secondNumber = 4;
const currentOperation = "divide";

const result = calculator.calculate(firstNumber, secondNumber, currentOperation);

console.log("Simple Calculator");
console.log("First number:", firstNumber);
console.log("Second number:", secondNumber);
console.log("Operation:", currentOperation);
console.log("Result:", result);
