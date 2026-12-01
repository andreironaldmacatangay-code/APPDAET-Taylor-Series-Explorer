import math
import sympy as sp

def build_series(term_function, n, start=0):
    terms = []
    partial_sums = []
    total = 0

    for k in range(start, start + n):
        term = term_function(k)
        total += term

        terms.append(term)
        partial_sums.append(total)

    return terms, partial_sums

def calculate_exponential(x, n):
    return build_series(
        lambda k: x**k / math.factorial(k),
        n
    )


def calculate_logarithm(x, n):
    if x <= 0:
        raise ValueError("Logarithm requires x > 0.")

    return build_series(
        lambda k: ((-1)**(k+1)) * ((x-1)**k) / k,
        n,
        start=1
    )


def calculate_sine(x, n):
    return build_series(
        lambda k: ((-1)**k) * x**(2*k+1) / math.factorial(2*k+1),
        n
    )


def calculate_cosine(x, n):
    return build_series(
        lambda k: ((-1)**k) * x**(2*k) / math.factorial(2*k),
        n
    )

def calculate_tangent(x, n):

    t = sp.Symbol("t")

    series = sp.series(
        sp.tan(t),
        t,
        0,
        2*n + 1
    ).removeO()

    return build_series(
        lambda k: float(series.coeff(t, 2*k+1))
        * x**(2*k+1),
        n
    )

def calculate_quotient(function, x, n):
    if function == "sinc":
        terms = []
        partial_sums = []

        term = 1.0
        total = 0.0

        for k in range(n):
            if k == 0:
                term = 1.0
            else:
                term *= -x**2 / ((2*k) * (2*k + 1))

            total += term
            terms.append(term)
            partial_sums.append(total)

        return terms, partial_sums

    elif function == "exp_quotient":

        return build_series(
            lambda k: x**k / math.factorial(k+1),
            n
        )

    elif function == "cos_quotient":

        return build_series(
            lambda k: ((-1)**k) * x**(2*k)
            / math.factorial(2*k+2),
            n
        )

    elif function == "tan_quotient":

        t = sp.Symbol("t")

        series = sp.series(
            sp.tan(t) / t,
            t,
            0,
            2*n + 1
        ).removeO()

        return build_series(
            lambda k: float(series.coeff(t, 2*k))
            * x**(2*k),
            n
        )

    elif function == "arctan_quotient":

        return build_series(
            lambda k: ((-1)**k) * x**(2*k)
            / (2*k+1),
            n
        )

    else:
        raise ValueError("Unknown quotient function.")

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

    elif function in (
        "sinc",
        "exp_quotient",
        "cos_quotient",
        "tan_quotient",
        "arctan_quotient"
    ):

        return calculate_quotient(function, x, n)

    else:
        raise ValueError("Unsupported mathematical function.")


# SYMBOLIC TAYLOR SERIES DISPLAY
def get_series_expression(function, n):

    x = sp.Symbol("x")

    if function == "exp":

        expression = sum(
            x**k / math.factorial(k)
            for k in range(n)
        )

    elif function == "ln":

        expression = sum(
            ((-1)**(k+1)) * (x-1)**k / k
            for k in range(1, n+1)
        )

    elif function == "sin":

        expression = sum(
            ((-1)**k) * x**(2*k+1)
            / math.factorial(2*k+1)
            for k in range(n)
        )

    elif function == "cos":

        expression = sum(
            ((-1)**k) * x**(2*k)
            / math.factorial(2*k)
            for k in range(n)
        )

    elif function == "sinc":

        expression = sum(
            ((-1)**k) * x**(2*k)
            / math.factorial(2*k+1)
            for k in range(n)
        )

    elif function == "tan":

        expression = sp.series(
            sp.tan(x),
            x,
            0,
            2*n + 1
        ).removeO()

    else:

        raise ValueError(
            "Symbolic expansion is not available for this function."
        )

    return sp.sstr(sp.expand(expression))
