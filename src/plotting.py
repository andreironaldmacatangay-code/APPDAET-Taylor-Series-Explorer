import math
import numpy as np
import matplotlib

matplotlib.use("TkAgg")

import matplotlib.pyplot as plt

from series import calculate_series


def get_reference_function(function):

    reference_functions = {
        "exp": math.exp,
        "ln": math.log,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "sinc": lambda x: 1.0 if x == 0 else math.sin(x) / x
    }

    if function not in reference_functions:
        raise ValueError("Unsupported mathematical function.")

    return reference_functions[function]


def plot_comparison(function, x, n):

    reference_function = get_reference_function(function)

    # Determine the Taylor expansion center.
    center = 1.0 if function == "ln" else 0.0

    # Automatically adjust the graph range.
    distance = abs(x - center)
    padding = max(0.5, distance * 0.15)

    minimum = min(center, x) - padding
    maximum = max(center, x) + padding

    # Logarithm requires positive x values.
    if function == "ln":
        minimum = max(0.01, minimum)

    # Generate graph points.
    x_values = np.linspace(minimum, maximum, 1000)

    reference_values = []
    approximation_values = []
    error_values = []

    # Determine spacing for tangent asymptote handling.
    step = (maximum - minimum) / 999
    tangent_gap = max(step * 1.5, 0.01)

    for value in x_values:

        value = float(value)

        try:
            # Avoid connecting tangent across vertical asymptotes.
            if function == "tan":

                distance_to_asymptote = abs(
                    (value % math.pi) - (math.pi / 2)
                )

                if distance_to_asymptote < tangent_gap:
                    reference_values.append(float("nan"))
                    approximation_values.append(float("nan"))
                    error_values.append(float("nan"))
                    continue

            # Calculate actual function value.
            reference = reference_function(value)

            # Calculate Taylor approximation.
            terms, partial_sums = calculate_series(
                function,
                value,
                n
            )

            approximation = partial_sums[-1]

            # Calculate absolute error.
            error = abs(reference - approximation)

            if not all(math.isfinite(v) for v in
                       (reference, approximation, error)):
                reference = float("nan")
                approximation = float("nan")
                error = float("nan")

        except (ValueError, OverflowError, ZeroDivisionError):
            reference = float("nan")
            approximation = float("nan")
            error = float("nan")

        reference_values.append(reference)
        approximation_values.append(approximation)
        error_values.append(error)

    # GRAPH 1: FUNCTION COMPARISON
    fig1, ax1 = plt.subplots(figsize=(10, 6))

    # Draw reference function first.
    ax1.plot(
        x_values,
        reference_values,
        label="Reference Function",
        linewidth=2.5,
        linestyle="-",
        alpha=0.75,
        zorder=2
    )

    # Draw Taylor approximation on top.
    ax1.plot(
        x_values,
        approximation_values,
        label="Taylor Approximation",
        linewidth=2,
        linestyle="--",
        alpha=1,
        zorder=3
    )

    ax1.axvline(
        x=x,
        linestyle=":",
        alpha=0.6,
        label="Selected x"
    )

    ax1.set_title(f"Function Comparison - {function}")
    ax1.set_xlabel("x")
    ax1.set_ylabel("Function Value")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    fig1.tight_layout()

    # GRAPH 2: APPROXIMATION ERROR
    fig2, ax2 = plt.subplots(figsize=(10, 6))

    ax2.plot(
        x_values,
        error_values,
        label="Absolute Approximation Error",
        linewidth=2
    )

    ax2.axvline(
        x=x,
        linestyle=":",
        alpha=0.6,
        label="Selected x"
    )

    ax2.set_title(f"Approximation Error - {function}")
    ax2.set_xlabel("x")
    ax2.set_ylabel("Absolute Error")
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    fig2.tight_layout()

    # Display both graphs.
    plt.show(block=True)
