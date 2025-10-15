# test_math_utils.py

import unittest

from record.variable_manager import (
    VariableCheck,
    VariableDoesNotExistError,
    VariableInvalidValueError,
    VariableManager,
)


class TestExecuteVariableAction(unittest.TestCase):

    def test_setting_constant(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("test", "0")
        self.assertEqual(variable_manager.get_variable_value("test"), 0)

    def test_setting_with_add_constant(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("test", "0+5")
        self.assertEqual(variable_manager.get_variable_value("test"), 5)

    def test_setting_with_subtract_constant(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("test", "10-5")
        self.assertEqual(variable_manager.get_variable_value("test"), 5)

    def test_setting_variable(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("var", "5")

        variable_manager.set_variable_action("test", "var")
        self.assertEqual(variable_manager.get_variable_value("test"), 5)

    def test_setting_with_add_variable(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("var", "5")

        variable_manager.set_variable_action("test", "var+10+var+20")
        self.assertEqual(variable_manager.get_variable_value("test"), 40)

    def test_setting_with_subtract_variable(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("var", "5")

        variable_manager.set_variable_action("test", "100-var")
        self.assertEqual(variable_manager.get_variable_value("test"), 95)

    def test_setting_when_value_is_not_valud(self):
        variable_manager = VariableManager()

        with self.assertRaises(VariableInvalidValueError) as context:
            variable_manager.set_variable_action("test", "+0")

        self.assertEqual(str(context.exception), "Invalid value '+0'!")

    def test_setting_with_variable_does_not_exist(self):

        variable_manager = VariableManager()

        with self.assertRaises(VariableDoesNotExistError) as context:
            variable_manager.set_variable_action("test", "100-var")

        self.assertEqual(str(context.exception), "Variable 'var' does not exist!")

    def test_check_variable_value_equal(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("var", "5")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="5", check=VariableCheck.EQUAL
        )
        self.assertEqual(result, True)

        variable_manager.set_variable_action("var2", "5")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="var2", check=VariableCheck.EQUAL
        )
        self.assertEqual(result, True)

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="100", check=VariableCheck.EQUAL
        )
        self.assertEqual(result, False)

    def test_check_variable_value_not_equal(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("var", "5")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="6", check=VariableCheck.NOT_EQUAL
        )
        self.assertEqual(result, True)

        variable_manager.set_variable_action("var2", "6")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="var2", check=VariableCheck.NOT_EQUAL
        )
        self.assertEqual(result, True)

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="5", check=VariableCheck.NOT_EQUAL
        )
        self.assertEqual(result, False)

    def test_check_variable_value_greater(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("var", "5")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="4", check=VariableCheck.GREATER
        )
        self.assertEqual(result, True)

        variable_manager.set_variable_action("var2", "4")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="var2", check=VariableCheck.GREATER
        )
        self.assertEqual(result, True)

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="100", check=VariableCheck.GREATER
        )
        self.assertEqual(result, False)

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="5", check=VariableCheck.GREATER
        )
        self.assertEqual(result, False)

    def test_check_variable_value_equal_or_greater(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("var", "5")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="4", check=VariableCheck.EQUAL_OR_GREATER
        )
        self.assertEqual(result, True)

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="5", check=VariableCheck.EQUAL_OR_GREATER
        )
        self.assertEqual(result, True)

        variable_manager.set_variable_action("var2", "4")
        variable_manager.set_variable_action("var3", "5")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="var2", check=VariableCheck.EQUAL_OR_GREATER
        )
        self.assertEqual(result, True)
        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="var3", check=VariableCheck.EQUAL_OR_GREATER
        )
        self.assertEqual(result, True)

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="100", check=VariableCheck.EQUAL_OR_GREATER
        )
        self.assertEqual(result, False)

    def test_check_variable_value_less(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("var", "3")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="4", check=VariableCheck.LESS
        )
        self.assertEqual(result, True)

        variable_manager.set_variable_action("var2", "5")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="var2", check=VariableCheck.LESS
        )
        self.assertEqual(result, True)

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="1", check=VariableCheck.LESS
        )
        self.assertEqual(result, False)

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="3", check=VariableCheck.LESS
        )
        self.assertEqual(result, False)

    def test_check_variable_value_equal_or_less(self):
        variable_manager = VariableManager()

        variable_manager.set_variable_action("var", "3")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="4", check=VariableCheck.EQUAL_OR_LESS
        )
        self.assertEqual(result, True)

        variable_manager.set_variable_action("var2", "5")

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="var2", check=VariableCheck.EQUAL_OR_LESS
        )
        self.assertEqual(result, True)

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="3", check=VariableCheck.EQUAL_OR_LESS
        )
        self.assertEqual(result, True)

        result = variable_manager.check_variable_value(
            variable_name="var", variable_value="1", check=VariableCheck.EQUAL_OR_LESS
        )
        self.assertEqual(result, False)
