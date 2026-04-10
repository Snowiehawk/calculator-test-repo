from dataclasses import dataclass, field
from datetime import datetime
import math
from typing import Dict, List, Optional

from expression_parser import evaluate_expression
from operations import CalculatorError, execute_function, execute_operator


@dataclass
class CalculatorSettings:
    precision: int = 4
    history_limit: int = 25
    auto_round: bool = True


@dataclass
class CalculationRecord:
    expression: str
    result: float
    variables_used: List[str] = field(default_factory=list)
    memory_after: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))


@dataclass
class SessionSnapshot:
    memory: float
    last_result: float
    history_count: int
    last_expression: Optional[str]
    variables: Dict[str, float]


class CalculatorEngine:
    RESERVED_NAMES = {"ans", "mem"}

    def __init__(self, settings=None):
        self.settings = settings or CalculatorSettings()
        self.memory = 0.0
        self.last_result = 0.0
        self.history = []
        self.variables = {
            "pi": math.pi,
            "e": math.e,
            "tax_rate": 7.25,
            "service_fee": 12.50,
        }

    def evaluate(self, expression):
        result, used_symbols = evaluate_expression(
            expression,
            self.resolve_symbol,
            self.apply_operator,
            self.apply_function,
        )

        normalized_result = self._normalize_value(result)
        self.last_result = normalized_result
        self._append_history(
            CalculationRecord(
                expression=expression,
                result=normalized_result,
                variables_used=used_symbols,
                memory_after=self.memory,
            )
        )
        return normalized_result

    def resolve_symbol(self, name):
        normalized_name = name.lower()

        if normalized_name == "ans":
            return self.last_result

        if normalized_name == "mem":
            return self.memory

        if normalized_name in self.variables:
            return self.variables[normalized_name]

        raise CalculatorError(f"Unknown variable: {name}")

    def set_variable(self, name, value):
        normalized_name = name.lower()

        if normalized_name in self.RESERVED_NAMES:
            raise CalculatorError(f"'{name}' is reserved and cannot be reassigned.")

        normalized_value = self._normalize_value(value)
        self.variables[normalized_name] = normalized_value
        return normalized_value

    def store_memory(self, value=None):
        if value is None:
            value = self.last_result

        self.memory = self._normalize_value(value)
        return self.memory

    def add_to_memory(self, value):
        self.memory = self._normalize_value(self.memory + value)
        return self.memory

    def subtract_from_memory(self, value):
        self.memory = self._normalize_value(self.memory - value)
        return self.memory

    def clear_memory(self):
        self.memory = 0.0

    def clear_history(self):
        self.history.clear()

    def apply_operator(self, symbol, left, right):
        return self._normalize_value(execute_operator(symbol, left, right))

    def apply_function(self, name, arguments):
        return self._normalize_value(execute_function(name, arguments))

    def format_value(self, value):
        numeric_value = float(value)

        if numeric_value.is_integer():
            return str(int(numeric_value))

        return f"{numeric_value:.{self.settings.precision}f}".rstrip("0").rstrip(".")

    def format_history(self):
        if not self.history:
            return ["No calculations have been recorded yet."]

        lines = []

        for index, record in enumerate(self.history, start=1):
            variable_text = ", ".join(record.variables_used) if record.variables_used else "none"
            lines.append(
                f"{index}. {record.expression} = {self.format_value(record.result)} "
                f"[vars: {variable_text}; memory: {self.format_value(record.memory_after)}; "
                f"time: {record.timestamp}]"
            )

        return lines

    def describe_variables(self):
        lines = []

        for name in sorted(self.variables):
            lines.append(f"{name} = {self.format_value(self.variables[name])}")

        lines.append(f"ans = {self.format_value(self.last_result)}")
        lines.append(f"mem = {self.format_value(self.memory)}")
        return lines

    def get_snapshot(self):
        last_expression = self.history[-1].expression if self.history else None
        return SessionSnapshot(
            memory=self.memory,
            last_result=self.last_result,
            history_count=len(self.history),
            last_expression=last_expression,
            variables=dict(self.variables),
        )

    def _append_history(self, record):
        self.history.append(record)

        if len(self.history) > self.settings.history_limit:
            self.history.pop(0)

    def _normalize_value(self, value):
        numeric_value = float(value)

        if self.settings.auto_round:
            return round(numeric_value, self.settings.precision)

        return numeric_value
