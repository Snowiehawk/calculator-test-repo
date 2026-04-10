import argparse

from calculator import CalculatorEngine, CalculatorError, CalculatorSettings


HELP_TEXT = """
Commands:
  <expression>         Evaluate an expression such as: sqrt(25) + 4 * 3
  set <name> <value>   Create or update a variable
  store <expression>   Evaluate an expression and store it in memory
  m+ <expression>      Evaluate an expression and add it to memory
  m- <expression>      Evaluate an expression and subtract it from memory
  vars                 Show all variables, ans, and mem
  history              Show calculation history
  snapshot             Show session state
  clear memory         Reset memory to zero
  clear history        Remove all history entries
  help                 Show this help text
  quit                 Exit the calculator
"""


def build_argument_parser():
    argument_parser = argparse.ArgumentParser(
        description="Run a richer calculator demo or interact with the calculator."
    )
    argument_parser.add_argument(
        "--expression",
        help="Evaluate one expression and print the result.",
    )
    argument_parser.add_argument(
        "--interactive",
        action="store_true",
        help="Start the interactive calculator shell.",
    )
    return argument_parser


def seed_engine(engine):
    engine.set_variable("hours_worked", 42)
    engine.set_variable("hourly_rate", 38.5)
    engine.set_variable("bonus", 120)
    engine.set_variable("days_in_month", 30)
    engine.store_memory(18.75)


def run_demo(engine):
    scenarios = [
        ("Payroll subtotal", "hours_worked * hourly_rate + bonus"),
        ("Payroll with tax", "ans + percent(ans, tax_rate)"),
        ("Daily rate", "ans / days_in_month"),
        ("Signal strength", "sqrt(square(12) + square(5))"),
        ("Peak value", "max(ans, mem + service_fee)"),
    ]

    print("Complex Calculator Demo")
    print("=======================")

    for label, expression in scenarios:
        result = engine.evaluate(expression)
        print(f"{label}: {expression} = {engine.format_value(result)}")

    engine.add_to_memory(engine.evaluate("avg(hours_worked, bonus)"))
    engine.subtract_from_memory(engine.evaluate("percent(mem, 10)"))

    print()
    print("Memory after adjustments:", engine.format_value(engine.memory))
    print("Snapshot:")
    print_snapshot(engine)
    print()
    print("History:")

    for line in engine.format_history():
        print(line)


def interactive_loop(engine):
    print("Interactive Complex Calculator")
    print("Type 'help' for commands and 'quit' to exit.")

    while True:
        raw_command = input("calc> ").strip()

        if not raw_command:
            continue

        if raw_command in {"quit", "exit"}:
            print("Closing calculator session.")
            break

        try:
            if raw_command == "help":
                print(HELP_TEXT.strip())
            elif raw_command == "vars":
                for line in engine.describe_variables():
                    print(line)
            elif raw_command == "history":
                for line in engine.format_history():
                    print(line)
            elif raw_command == "snapshot":
                print_snapshot(engine)
            elif raw_command == "clear memory":
                engine.clear_memory()
                print("Memory cleared.")
            elif raw_command == "clear history":
                engine.clear_history()
                print("History cleared.")
            elif raw_command.startswith("set "):
                handle_set_command(engine, raw_command)
            elif raw_command.startswith("store "):
                expression = raw_command[6:].strip()
                result = engine.evaluate(expression)
                engine.store_memory(result)
                print(f"Stored {engine.format_value(result)} in memory.")
            elif raw_command.startswith("m+ "):
                expression = raw_command[3:].strip()
                result = engine.evaluate(expression)
                updated_memory = engine.add_to_memory(result)
                print(f"Memory is now {engine.format_value(updated_memory)}.")
            elif raw_command.startswith("m- "):
                expression = raw_command[3:].strip()
                result = engine.evaluate(expression)
                updated_memory = engine.subtract_from_memory(result)
                print(f"Memory is now {engine.format_value(updated_memory)}.")
            else:
                result = engine.evaluate(raw_command)
                print(f"Result: {engine.format_value(result)}")
        except CalculatorError as error:
            print(f"Error: {error}")


def handle_set_command(engine, raw_command):
    parts = raw_command.split(maxsplit=2)

    if len(parts) != 3:
        raise CalculatorError("Usage: set <name> <value>")

    variable_name = parts[1]
    value_expression = parts[2]

    try:
        value = float(value_expression)
    except ValueError:
        value = engine.evaluate(value_expression)

    stored_value = engine.set_variable(variable_name, value)
    print(f"{variable_name} = {engine.format_value(stored_value)}")


def print_snapshot(engine):
    snapshot = engine.get_snapshot()
    print(f"History count: {snapshot.history_count}")
    print(f"Last result: {engine.format_value(snapshot.last_result)}")
    print(f"Memory: {engine.format_value(snapshot.memory)}")
    print(f"Last expression: {snapshot.last_expression or 'none'}")


def main():
    argument_parser = build_argument_parser()
    arguments = argument_parser.parse_args()
    settings = CalculatorSettings(precision=4, history_limit=50, auto_round=True)
    engine = CalculatorEngine(settings)
    seed_engine(engine)

    if arguments.expression:
        try:
            result = engine.evaluate(arguments.expression)
            print(engine.format_value(result))
        except CalculatorError as error:
            print(f"Error: {error}")
        return

    if arguments.interactive:
        interactive_loop(engine)
        return

    run_demo(engine)


if __name__ == "__main__":
    main()
