from dataclasses import dataclass

from operations import (
    CalculatorError,
    get_function_arity,
    get_operator_associativity,
    get_operator_precedence,
    is_function,
)


@dataclass
class Token:
    kind: str
    value: str


def tokenize(expression):
    tokens = []
    index = 0
    previous_kind = None

    while index < len(expression):
        character = expression[index]

        if character.isspace():
            index += 1
            continue

        if character == "-" and _can_start_negative_number(previous_kind):
            next_character = expression[index + 1] if index + 1 < len(expression) else ""

            if next_character.isdigit() or next_character == ".":
                start = index
                index += 1
                decimal_count = 0

                while index < len(expression):
                    current_character = expression[index]

                    if current_character == ".":
                        decimal_count += 1
                        if decimal_count > 1:
                            raise CalculatorError("Invalid number with multiple decimal points.")
                    elif not current_character.isdigit():
                        break

                    index += 1

                number_text = expression[start:index]
                _validate_number(number_text)
                tokens.append(Token("number", number_text))
                previous_kind = "number"
                continue

        if character.isdigit() or character == ".":
            start = index
            decimal_count = 0

            while index < len(expression):
                current_character = expression[index]

                if current_character == ".":
                    decimal_count += 1
                    if decimal_count > 1:
                        raise CalculatorError("Invalid number with multiple decimal points.")
                elif not current_character.isdigit():
                    break

                index += 1

            number_text = expression[start:index]
            _validate_number(number_text)
            tokens.append(Token("number", number_text))
            previous_kind = "number"
            continue

        if character.isalpha() or character == "_":
            start = index
            index += 1

            while index < len(expression) and (
                expression[index].isalnum() or expression[index] == "_"
            ):
                index += 1

            tokens.append(Token("identifier", expression[start:index]))
            previous_kind = "identifier"
            continue

        if character in "+-*/^%":
            tokens.append(Token("operator", character))
            previous_kind = "operator"
            index += 1
            continue

        if character == "(":
            tokens.append(Token("left_paren", character))
            previous_kind = "left_paren"
            index += 1
            continue

        if character == ")":
            tokens.append(Token("right_paren", character))
            previous_kind = "right_paren"
            index += 1
            continue

        if character == ",":
            tokens.append(Token("comma", character))
            previous_kind = "comma"
            index += 1
            continue

        raise CalculatorError(f"Unexpected character: {character}")

    return tokens


def to_rpn(tokens):
    output = []
    operator_stack = []

    for index, token in enumerate(tokens):
        if token.kind == "number":
            output.append(token)
            continue

        if token.kind == "identifier":
            next_token = tokens[index + 1] if index + 1 < len(tokens) else None

            if next_token and next_token.kind == "left_paren":
                if not is_function(token.value):
                    raise CalculatorError(f"Unknown function: {token.value}")

                operator_stack.append(Token("function", token.value.lower()))
            else:
                output.append(Token("variable", token.value))

            continue

        if token.kind == "operator":
            while operator_stack and operator_stack[-1].kind == "operator":
                top_operator = operator_stack[-1].value
                current_precedence = get_operator_precedence(token.value)
                top_precedence = get_operator_precedence(top_operator)
                associativity = get_operator_associativity(token.value)

                should_pop = (
                    associativity == "left" and current_precedence <= top_precedence
                ) or (
                    associativity == "right" and current_precedence < top_precedence
                )

                if not should_pop:
                    break

                output.append(operator_stack.pop())

            operator_stack.append(token)
            continue

        if token.kind == "left_paren":
            operator_stack.append(token)
            continue

        if token.kind == "comma":
            while operator_stack and operator_stack[-1].kind != "left_paren":
                output.append(operator_stack.pop())

            if not operator_stack:
                raise CalculatorError("Misplaced comma or mismatched parentheses.")

            continue

        if token.kind == "right_paren":
            while operator_stack and operator_stack[-1].kind != "left_paren":
                output.append(operator_stack.pop())

            if not operator_stack:
                raise CalculatorError("Mismatched parentheses.")

            operator_stack.pop()

            if operator_stack and operator_stack[-1].kind == "function":
                output.append(operator_stack.pop())

            continue

    while operator_stack:
        token = operator_stack.pop()

        if token.kind in {"left_paren", "right_paren"}:
            raise CalculatorError("Mismatched parentheses.")

        output.append(token)

    return output


def evaluate_expression(expression, symbol_resolver, operator_executor, function_executor):
    tokens = tokenize(expression)
    rpn_tokens = to_rpn(tokens)
    value_stack = []
    used_symbols = []

    for token in rpn_tokens:
        if token.kind == "number":
            value_stack.append(float(token.value))
            continue

        if token.kind == "variable":
            value_stack.append(symbol_resolver(token.value))
            used_symbols.append(token.value)
            continue

        if token.kind == "operator":
            if len(value_stack) < 2:
                raise CalculatorError("Not enough values for the requested operation.")

            right = value_stack.pop()
            left = value_stack.pop()
            value_stack.append(operator_executor(token.value, left, right))
            continue

        if token.kind == "function":
            arity = get_function_arity(token.value)

            if len(value_stack) < arity:
                raise CalculatorError(
                    f"Function '{token.value}' does not have enough arguments."
                )

            arguments = value_stack[-arity:]
            del value_stack[-arity:]
            value_stack.append(function_executor(token.value, arguments))

    if len(value_stack) != 1:
        raise CalculatorError("The expression could not be evaluated cleanly.")

    return value_stack[0], used_symbols


def _can_start_negative_number(previous_kind):
    return previous_kind in {None, "operator", "left_paren", "comma"}


def _validate_number(number_text):
    if number_text in {".", "-.", "-"}:
        raise CalculatorError(f"Invalid number: {number_text}")
