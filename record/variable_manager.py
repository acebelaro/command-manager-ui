from enum import Enum
from typing import Callable, Dict, List, Tuple


class VariableAction(Enum):
    NONE = 0
    ADD = 1
    SUBTRACT = 2


class VariableDoesNotExistError(Exception):

    def __init__(self, variable_name: str):
        super().__init__(f"Variable '{variable_name}' does not exist!")


class VariableEmptyValueError(Exception):

    def __init__(self):
        super().__init__(f"Empty value!")


class VariableInvalidValueError(Exception):

    def __init__(self, value: str):
        super().__init__(f"Invalid value '{value}'!")


def add(a: int, b: int) -> int:
    return a + b


def subtract(a: int, b: int) -> int:
    return a - b


ACTION_STRING_MAP: Dict[str, Callable[[int, int], int]] = {
    "+": add,
    "-": subtract,
}


class VariableCheck(Enum):
    EQUAL = "=="
    NOT_EQUAL = "!="
    GREATER = ">"
    EQUAL_OR_GREATER = ">="
    LESS = "<"
    EQUAL_OR_LESS = "<="


CHECK_FUNCTION_MAP: Dict[VariableCheck, Callable[[int, int], bool]] = {
    VariableCheck.EQUAL: lambda x, y: x == y,
    VariableCheck.NOT_EQUAL: lambda x, y: x != y,
    VariableCheck.GREATER: lambda x, y: x > y,
    VariableCheck.EQUAL_OR_GREATER: lambda x, y: x >= y,
    VariableCheck.LESS: lambda x, y: x < y,
    VariableCheck.EQUAL_OR_LESS: lambda x, y: x <= y,
}


class VariableManager:

    def __init__(self):
        pass
        self._variables: Dict[str, int] = {}

    def get_variable_value(self, variable_name: str) -> int:
        if variable_name in self._variables:
            return self._variables[variable_name]
        else:
            raise VariableDoesNotExistError(variable_name=variable_name)

    def evaluate_value(self, variable_value: str) -> int:
        tokens: List[str] = VariableManager._get_value_tokens(
            variable_value=variable_value
        )
        token_count = len(tokens)

        if token_count == 0:
            raise VariableEmptyValueError()
        elif tokens[0] in ACTION_STRING_MAP:
            raise VariableInvalidValueError(value=variable_value)

        current_value = 0
        value_token = tokens[0]
        if value_token.isnumeric():
            current_value = int(value_token)
        else:
            current_value = self.get_variable_value(variable_name=value_token)

        index = 1
        while index < token_count:
            action = None
            action_token = tokens[index]
            if action_token in ACTION_STRING_MAP:
                action = ACTION_STRING_MAP[action_token]
            else:
                raise VariableInvalidValueError(value=variable_value)
            index = index + 1

            if action and index < token_count:
                # value token
                value = 0
                value_token = tokens[index]
                if value_token.isnumeric():
                    value = int(value_token)
                else:
                    value = self.get_variable_value(variable_name=value_token)
                current_value = action(current_value, value)
                index = index + 1

        return current_value

    def set_variable_action(self, variable_name: str, variable_value: str):
        self._variables[variable_name] = self.evaluate_value(
            variable_value=variable_value
        )

    def check_variable_value(
        self, variable_name: str, variable_value: str, check: VariableCheck
    ) -> bool:
        result = False
        current_value = self.get_variable_value(variable_name=variable_name)
        compare_value = 0
        if variable_value.isnumeric():
            compare_value = int(variable_value)
        else:
            compare_value = self.get_variable_value(variable_name=variable_value)
        if check in CHECK_FUNCTION_MAP:
            result = CHECK_FUNCTION_MAP[check](current_value, compare_value)

        return result

    def reset(self):
        self._variables = {}

    @staticmethod
    def _get_value_tokens(variable_value: str) -> List[str]:
        tokens: List[str] = []
        value = ""
        while variable_value != "":
            current_char = variable_value[:1]
            if current_char in ACTION_STRING_MAP:
                if value != "":
                    tokens.append(value)
                    value = ""
                tokens.append(current_char)
            else:
                value = value + current_char
            variable_value = variable_value[1:]
        if value != "":
            tokens.append(value)
        return tokens

    @staticmethod
    def _get_next_variable(
        variable_value: str,
    ) -> Tuple[str, str]:
        value = ""
        index = 0
        length = len(variable_value)
        while index < length:
            current_char = variable_value[index : index + 1]
            if current_char in ACTION_STRING_MAP:
                value = variable_value[0:index]
                variable_value = variable_value[index:]
                break
            index = index + 1
        if index >= length:
            value = variable_value
            variable_value = ""
        return value, variable_value
