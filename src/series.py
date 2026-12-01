import math
import sympy as sp
import re


# Convert numbers and pi expressions into numerical values.
def parse_x_value(value):
    expression = value.strip()

    if not expression:
        raise ValueError("Please enter a value for x.")

    if not re.fullmatch(r"[0-9piPI+\-*/().\s]+", expression):
        raise ValueError("Invalid expression. Examples: pi, pi/2, 3*pi/4.")

    try:
        parsed = sp.sympify(expression, locals={"pi": sp.pi})

        if parsed.free_symbols or parsed.is_real is not True:
            raise ValueError("Please enter a valid real number.")

        result = float(parsed.evalf())

        if not math.isfinite(result):
            raise ValueError("The value of x must be finite.")

        return result

    except (sp.SympifyError, TypeError, ValueError, OverflowError):
        raise ValueError("Invalid x expression.")


# Build individual terms and running partial sums.
def build_series(term_function, n, start=0):
    if n < 1:
        raise ValueError("Number of terms must be at least 1.")

    terms = []
    partial_sums = []
    total = 0.0

    for k in range(start, start + n):
        term = float(term_function(k))
        total += term
        terms.append(term)
        partial_sums.append(total)

    return terms, partial_sums


def calculate_exponential(x, n):
    return build_series(
        lambda k: x**k / math.factorial(k), n
    )


def calculate_logarithm(x, n):
    if x <= 0:
        raise ValueError("Logarithm requires x > 0.")

    return build_series(
        lambda k: ((-1)**(k + 1)) * ((x - 1)**k) / k,
        n,
        start=1
    )


def calculate_sine(x, n):
    return build_series(
        lambda k: ((-1)**k) * x**(2*k + 1)
        / math.factorial(2*k + 1),
        n
    )


def calculate_cosine(x, n):
    return build_series(
        lambda k: ((-1)**k) * x**(2*k)
        / math.factorial(2*k),
        n
    )


def calculate_tangent(x, n):
    t = sp.Symbol("t")
    expansion = sp.series(sp.tan(t), t, 0, 2*n).removeO()

    return build_series(
        lambda k: float(expansion.coeff(t, 2*k + 1))
        * x**(2*k + 1),
        n
    )


# Taylor series for sin(x)/x.
def calculate_sinc(x, n):
    return build_series(
        lambda k: ((-1)**k) * x**(2*k)
        / math.factorial(2*k + 1),
        n
    )


# Complete infinite-series representations.
def get_series_formula(function):
    formulas = {
        "exp": "exp(x) = 1 + x/1! + x^2/2! + x^3/3! + ...",
        "ln": "ln(x) = (x-1) - (x-1)^2/2 + (x-1)^3/3 - ...",
        "sin": "sin(x) = x - x^3/3! + x^5/5! - ...",
        "cos": "cos(x) = 1 - x^2/2! + x^4/4! - ...",
        "tan": "tan(x) = x + x^3/3 + 2x^5/15 + 17x^7/315 + ...",
        "sinc": "sin(x)/x = 1 - x^2/3! + x^4/5! - x^6/7! + ..."
    }

    if function not in formulas:
        raise ValueError("Unsupported mathematical function.")

    return formulas[function]


# Main calculation dispatcher.
def calculate_series(function, x, n):
    if function == "exp":
        return calculate_exponential(x, n)

    elif function == "ln":
        return calculate_logarithm(x, n)

    elif function == "sin":
        return calculate_sine(x, n)

    elif function == "cos":
        return calculate_cosine(x, n)

    elif function == "tan":
        return calculate_tangent(x, n)

    elif function == "sinc":
        return calculate_sinc(x, n)

    else:
        raise ValueError("Unsupported mathematical function.")
