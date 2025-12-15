from .calculator import evaluate_expression, CalculatorError
from .handwriting_recognizer import (
    recognize_expression_from_image,
    HandwritingRecognizerError,
)


def manual_mode():
    """Let the user type expressions directly."""
    print("\n[Manual Mode] Type math expressions. 'q' to go back.\n")

    while True:
        expr = input("expr >>> ").strip()

        if expr.lower() in {"q", "quit", "exit"}:
            print("Returning to main menu...\n")
            break

        if not expr:
            continue

        try:
            result = evaluate_expression(expr)
            print(f"= {result}\n")
        except CalculatorError as e:
            print(f"Error: {e}\n")
        except Exception as e:
            print(f"Unexpected error: {e}\n")


def handwriting_mode():
    """Handwriting mode using the recognizer module."""
    print("\n[Handwriting Mode]")
    print("Enter an image file path (JPEG/PNG).")
    print("Type 'q' to go back.\n")

    while True:
        path = input("image path >>> ").strip()

        if path.lower() in {"q", "quit", "exit"}:
            print("Returning to main menu...\n")
            break

        if not path:
            continue

        try:
            expr = recognize_expression_from_image(path)
            print(f"Recognized expression (plain): {expr}")

            try:
                result = evaluate_expression(expr)
                print(f"Result: {result}\n")
            except CalculatorError as e:
                print(f"Could not evaluate expression: {e}\n")

        except HandwritingRecognizerError as e:
            print(f"Handwriting recognition error: {e}\n")
        except Exception as e:
            print(f"Unexpected error: {e}\n")


def main():
    while True:
        print("=== Handwriting Calculator ===")
        print("1) Manual input mode")
        print("2) Handwriting mode")
        print("q) Quit")
        choice = input("Choose an option: ").strip().lower()

        if choice == "1":
            manual_mode()
        elif choice == "2":
            handwriting_mode()
        elif choice in {"q", "quit", "exit"}:
            print("Goodbye!")
            break
        else:
            print("Invalid choice, please try again.\n")


if __name__ == "__main__":
    main()