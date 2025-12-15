from flask import Flask, render_template, request
import os
import tempfile

from .calculator import evaluate_expression, CalculatorError
from .handwriting_recognizer import (
    recognize_expression_from_image,
    HandwritingRecognizerError,
)

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    recognized_expr = None
    input_expr = None

    if request.method == "POST":
        mode = request.form.get("mode", "text")

        if mode == "text":
            # Text mode: evaluate typed expression
            input_expr = request.form.get("expression", "").strip()
            if input_expr:
                try:
                    result = evaluate_expression(input_expr)
                except CalculatorError as e:
                    error = f"Calculator error: {e}"
                except Exception as e:
                    error = f"Unexpected error: {e}"
            else:
                error = "Please enter an expression."
        else:
            # Handwriting mode: handle uploaded image
            file = request.files.get("image")
            if file and file.filename:
                try:
                    # Save to a temporary file
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                        file.save(tmp.name)
                        tmp_path = tmp.name

                    try:
                        recognized_expr = recognize_expression_from_image(tmp_path)
                        input_expr = recognized_expr
                        try:
                            result = evaluate_expression(recognized_expr)
                        except CalculatorError as e:
                            error = f"Could not evaluate recognized expression: {e}"
                    finally:
                        # Clean up temp file
                        if os.path.exists(tmp_path):
                            os.remove(tmp_path)

                except HandwritingRecognizerError as e:
                    error = f"Handwriting recognition error: {e}"
                except Exception as e:
                    error = f"Unexpected error during recognition: {e}"
            else:
                error = "Please upload an image file."

    return render_template(
        "index.html",
        result=result,
        error=error,
        recognized_expr=recognized_expr,
        input_expr=input_expr,
    )


if __name__ == "__main__":
    # Run the Flask dev server
    app.run(debug=True)