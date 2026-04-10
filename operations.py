import math


class CalculatorError(Exception):
    pass


def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    if b == 0:
        raise CalculatorError("Cannot divide by zero.")

    return a / b


def power(a, b):
    return a**b


def modulus(a, b):
    if b == 0:
        raise CalculatorError("Cannot use modulus with zero.")

    return a % b


def square_root(value):
    if value < 0:
        raise CalculatorError("Cannot calculate the square root of a negative number.")

    return math.sqrt(value)


def square(value):
    return value * value


def absolute(value):
    return abs(value)


def negate(value):
    return -value


def percentage(base, rate):
    return base * (rate / 100)


def maximum(a, b):
    return max(a, b)


def minimum(a, b):
    return min(a, b)


def average(a, b):
    return (a + b) / 2


OPERATORS = {
    "+": {"precedence": 1, "associativity": "left", "function": add},
    "-": {"precedence": 1, "associativity": "left", "function": subtract},
    "*": {"precedence": 2, "associativity": "left", "function": multiply},
    "/": {"precedence": 2, "associativity": "left", "function": divide},
    "%": {"precedence": 2, "associativity": "left", "function": modulus},
    "^": {"precedence": 3, "associativity": "right", "function": power},
}

FUNCTIONS = {
    "sqrt": {"arity": 1, "function": square_root},
    "square": {"arity": 1, "function": square},
    "abs": {"arity": 1, "function": absolute},
    "neg": {"arity": 1, "function": negate},
    "percent": {"arity": 2, "function": percentage},
    "max": {"arity": 2, "function": maximum},
    "min": {"arity": 2, "function": minimum},
    "avg": {"arity": 2, "function": average},
}


def execute_operator(symbol, left, right):
    if symbol not in OPERATORS:
        raise CalculatorError(f"Unsupported operator: {symbol}")

    return OPERATORS[symbol]["function"](left, right)


def execute_function(name, arguments):
    normalized_name = name.lower()

    if normalized_name not in FUNCTIONS:
        raise CalculatorError(f"Unknown function: {name}")

    definition = FUNCTIONS[normalized_name]
    expected_arity = definition["arity"]

    if len(arguments) != expected_arity:
        raise CalculatorError(
            f"Function '{name}' expects {expected_arity} arguments, got {len(arguments)}."
        )

    return definition["function"](*arguments)


def is_operator(symbol):
    return symbol in OPERATORS


def is_function(name):
    return name.lower() in FUNCTIONS


def get_operator_precedence(symbol):
    if symbol not in OPERATORS:
        raise CalculatorError(f"Unknown operator: {symbol}")

    return OPERATORS[symbol]["precedence"]


def get_operator_associativity(symbol):
    if symbol not in OPERATORS:
        raise CalculatorError(f"Unknown operator: {symbol}")

    return OPERATORS[symbol]["associativity"]


def get_function_arity(name):
    normalized_name = name.lower()

    if normalized_name not in FUNCTIONS:
        raise CalculatorError(f"Unknown function: {name}")

    return FUNCTIONS[normalized_name]["arity"]
