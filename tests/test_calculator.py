from src.calculator import evaluate_expression, CalculatorError

def test_basic_operations():
    assert evaluate_expression("1+2") == 3
    assert evaluate_expression("10 - 3") == 7
    assert evaluate_expression("2*5") == 10
    assert evaluate_expression("8/2") == 4

def test_precedence_and_parentheses():
    assert evaluate_expression("2+3*4") == 14
    assert evaluate_expression("(2+3)*4") == 20

def test_power_and_unary():
    assert evaluate_expression("2**3") == 8
    assert evaluate_expression("-5") == -5
    assert evaluate_expression("-(2+3)") == -5

def test_invalid_input():
    try:
        evaluate_expression("abc")
    except CalculatorError:
        pass
    else:
        assert False, "Expected CalculatorError for invalid input"