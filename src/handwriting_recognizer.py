import base64
import os
import io
import re
from typing import Optional

import requests
from PIL import Image


class HandwritingRecognizerError(Exception):
    """Custom exception for handwriting recognition errors."""
    pass


def _get_mathpix_credentials() -> tuple[str, str]:
    app_id = os.environ.get("MATHPIX_APP_ID")
    app_key = os.environ.get("MATHPIX_APP_KEY")

    if not app_id or not app_key:
        raise HandwritingRecognizerError(
            "Mathpix credentials not set. "
            "Please set MATHPIX_APP_ID and MATHPIX_APP_KEY environment variables."
        )
    return app_id, app_key


def _encode_image_to_base64(image_path: str) -> str:
    if not os.path.exists(image_path):
        raise HandwritingRecognizerError(f"Image file not found: {image_path}")

    try:
        with Image.open(image_path) as img:
            # Convert to RGB just in case (some formats are 'P', 'RGBA', etc.)
            img = img.convert("RGB")

            # Resize if too big (to keep under Mathpix limits)
            max_size = 1500  # max width/height in pixels
            img.thumbnail((max_size, max_size))

            # Save to an in-memory buffer as JPEG
            buffer = io.BytesIO()
            img.save(buffer, format="JPEG", quality=80)
            image_bytes = buffer.getvalue()

    except OSError as e:
        raise HandwritingRecognizerError(f"Failed to read or process image: {e}") from e

    return base64.b64encode(image_bytes).decode("utf-8")


def _latex_to_plain(expr: str) -> str:
    """
    Convert simple LaTeX-style math from Mathpix into a plain expression
    that our calculator can understand.
    """
    s = expr.strip()

    # Remove \(...\) or \[...\] wrappers
    if (s.startswith(r"\(") and s.endswith(r"\)")) or (
        s.startswith(r"\[") and s.endswith(r"\]")
    ):
        s = s[2:-2].strip()

    # Remove \left and \right
    s = s.replace(r"\left", "").replace(r"\right", "")
    # Handle \operatorname(Sin) or \operatorname{Sin} -> Sin
    s = re.sub(
        r"\\operatorname\s*[{(]\s*([A-Za-z]+)\s*[})]",
        r"\1",
        s,
    )

    # Normalize capitalized trig names: Sin -> sin, Cos -> cos, Tan -> tan
    s = s.replace("Sin", "sin").replace("Cos", "cos").replace("Tan", "tan")
    # Replace common operators, constants, and function names
    replacements = {
        # operators
        r"\times": "*",
        r"\cdot": "*",
        r"\div": "/",
        # constants
        r"\pi": "pi",
        # trig / functions
        r"\sin": "sin",
        r"\cos": "cos",
        r"\tan": "tan",
        r"\log": "log",
        r"\ln": "log",   # treat ln as log (natural log)
        r"\exp": "exp",
        # greek letters (we'll treat as variable names if they survive, e.g. theta)
        r"\theta": "theta",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)

    # Convert LaTeX-style log with base: \log_{b}(x) -> logb(x)
    log_base_pattern = re.compile(r"\\log\s*_\s*{\s*([^}]+)\s*}\s*\(\s*([^)]*)\s*\)")
    s = log_base_pattern.sub(r"log\1(\2)", s)

    # Also handle \log_{b} x (no parentheses)
    log_base_no_paren = re.compile(r"\\log\s*_\s*{\s*([^}]+)\s*}\s*([A-Za-z0-9\.\+\-\*/]+)")
    s = log_base_no_paren.sub(r"log\1(\2)", s)

    # --- Handle \frac{a}{b} → (a/b) ---
    frac_pattern = re.compile(r"\\frac\s*{([^}]*)}\s*{([^}]*)}")
    while True:
        m = frac_pattern.search(s)
        if not m:
            break
        num, den = m.group(1), m.group(2)
        s = s[:m.start()] + f"({num}/{den})" + s[m.end():]

    # --- Handle \sqrt{a} → (a)**0.5 ---
    sqrt_pattern = re.compile(r"\\sqrt\s*{([^}]*)}")
    while True:
        m = sqrt_pattern.search(s)
        if not m:
            break
        inside = m.group(1)
        s = s[:m.start()] + f"({inside})**0.5" + s[m.end():]

    # --- Handle exponents a^{b} → a**(b) ---
    exp_braced_pattern = re.compile(r"([0-9A-Za-z\)])\s*\^{\s*([^}]+)\s*}")
    while True:
        m = exp_braced_pattern.search(s)
        if not m:
            break
        base, power = m.group(1), m.group(2)
        s = s[:m.start()] + f"{base}**({power})" + s[m.end():]

    # --- Handle simple a^b (no braces) → a**b ---
    exp_simple_pattern = re.compile(r"([0-9A-Za-z\)])\s*\^\s*([0-9A-Za-z\()]+)")
    while True:
        m = exp_simple_pattern.search(s)
        if not m:
            break
        base, power = m.group(1), m.group(2)
        s = s[:m.start()] + f"{base}**({power})" + s[m.end():]

    # Remove stray curly braces if any remain
    s = s.replace("{", "(").replace("}", ")")

    # Remove all spaces
    s = "".join(s.split())

    return s


def recognize_expression_from_image(image_path: str) -> str:
    """
    Use the Mathpix API to recognize a math expression from a handwritten image.

    Args:
        image_path: Path to the image file.

    Returns:
        A string containing a math expression, e.g. "2+3*4".

    Raises:
        HandwritingRecognizerError: If anything goes wrong.
    """
    if not image_path:
        raise HandwritingRecognizerError("Image path is empty.")

    app_id, app_key = _get_mathpix_credentials()
    image_b64 = _encode_image_to_base64(image_path)

    url = "https://api.mathpix.com/v3/text"

    headers = {
        "app_id": app_id,
        "app_key": app_key,
        "Content-type": "application/json",
    }

    payload = {
        "src": f"data:image/jpeg;base64,{image_b64}",
        "formats": ["text"],  # we only care about 'text' for now
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
    except requests.RequestException as e:
        raise HandwritingRecognizerError(f"Request to Mathpix failed: {e}") from e

    if response.status_code != 200:
        raise HandwritingRecognizerError(
            f"Mathpix API error: HTTP {response.status_code} - {response.text}"
        )

    try:
        data = response.json()
    except ValueError as e:
        raise HandwritingRecognizerError(f"Invalid JSON response from Mathpix: {e}") from e

    # If Mathpix reports an error in the payload
    if "error" in data:
        msg = data.get("error_info", {}).get("message", data["error"])
        raise HandwritingRecognizerError(f"Mathpix error: {msg}")

    expr: Optional[str] = data.get("text")
    if not expr:
        raise HandwritingRecognizerError(
            f"Mathpix did not return a 'text' field. Full response: {data}"
        )

    expr = expr.strip()
    if not expr:
        raise HandwritingRecognizerError(
            f"Mathpix returned an empty expression. Full response: {data}"
        )

    # Normalize text-style base logs like: log_(2)(8) -> log2(8)
    expr = re.sub(
        r"log_\s*\(\s*([^()]+)\s*\)\s*\(\s*([^()]+)\s*\)",
        r"log\1(\2)",
        expr,
    )

    # If it looks LaTeX-y, normalize it
    if any(token in expr for token in ["\\", "frac", "times", "cdot", "sqrt", "log"]):
        plain = _latex_to_plain(expr)
    else:
        plain = expr

    # Insert implied multiplication between numbers and pi/e, e.g. 2pi -> 2*pi, pi2 -> pi*2
    plain = re.sub(r'(\d)(pi|e)\b', r'\1*\2', plain)   # 2pi -> 2*pi
    plain = re.sub(r'\b(pi|e)(\d)', r'\1*\2', plain)   # pi2 -> pi*2
    # Normalize text-style base logs like: log_(2)(8) -> log2(8)
    plain = re.sub(
        r"log_\s*\(\s*([0-9]+)\s*\)\s*\(\s*([0-9A-Za-z\.\+\-\*/]+)\s*\)",
        r"log\1(\2)",
        plain,
    )

    return plain
    return plain