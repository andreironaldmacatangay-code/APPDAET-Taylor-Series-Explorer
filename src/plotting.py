
"""
Taylor Series Mathematical Explorer
Graph Visualization Module

Features:
- Large graph display
- Automatic graph positioning around selected x
- Controlled zoom buttons
- Controlled movement buttons
- Reset graph view
- Live X-axis range indicator
- Reference function and Taylor approximation
"""

import tkinter as tk
from tkinter import ttk

import numpy as np
import sympy as sp
import matplotlib

matplotlib.use("TkAgg")

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from series import get_series_expression


def get_reference_function(function):
    reference_functions = {
        "exp": np.exp,
        "ln": np.log,
        "sin": np.sin,
        "cos": np.cos,
        "tan": np.tan,
        "sinc": lambda x: np.divide(
            np.sin(x),
            x,
            out=np.ones_like(x, dtype=float),
            where=x != 0
        )
    }

    if function not in reference_functions:
        raise ValueError("Unsupported mathematical function.")

    return reference_functions[function]


def plot_comparison(parent, function, x, n):

    # Clear previous graph
    for widget in parent.winfo_children():
        widget.destroy()

    # Set initial viewing range around selected x
    if function == "ln":
        minimum = 0.01
        maximum = 2.0



    elif function == "tan":

        minimum = max(-1.4, x - 1.0)

        maximum = min(1.4, x + 1.0)


    elif function == "sinc":

        minimum = -10

        maximum = 10


    else:

        half_width = min(2.5, max(1.0, 0.65 * np.sqrt(n)))

        minimum = x - half_width

        maximum = x + half_width

    reference_function = get_reference_function(function)

    # Generate Taylor polynomial
    symbol = sp.Symbol("x")

    expression = sp.sympify(
        get_series_expression(function, n)
    )

    approximation_function = sp.lambdify(
        symbol,
        expression,
        modules="numpy"
    )

    # Calculate graph values
    def calculate_graph_values(minimum_x, maximum_x):

        number_of_points = max(
            3000,
            min(100000, int((maximum_x - minimum_x) * 500))
        )

        x_values = np.linspace(
            minimum_x,
            maximum_x,
            number_of_points
        )

        with np.errstate(
            over="ignore",
            divide="ignore",
            invalid="ignore"
        ):

            reference_values = np.asarray(
                reference_function(x_values),
                dtype=float
            )

            approximation_values = np.asarray(
                approximation_function(x_values),
                dtype=float
            )

        reference_values[
            ~np.isfinite(reference_values)
        ] = np.nan

        approximation_values[
            ~np.isfinite(approximation_values)
        ] = np.nan

        # Hide tangent asymptotes
        if function == "tan":
            # Find distance from the nearest vertical asymptote
            distance_to_asymptote = np.abs(
                (x_values - np.pi / 2 + np.pi / 2) % np.pi
                - np.pi / 2
            )

            # Create a visible gap around each asymptote
            reference_values[
                distance_to_asymptote < 0.08
                ] = np.nan

            reference_values[
                np.abs(reference_values) > 50
                ] = np.nan

        return (
            x_values,
            reference_values,
            approximation_values
        )

    # Create large graph
    fig = Figure(
        figsize=(16, 10),
        dpi=120
    )

    ax = fig.add_subplot(111)

    (
        x_values,
        reference_values,
        approximation_values
    ) = calculate_graph_values(minimum, maximum)

    reference_line, = ax.plot(
        x_values,
        reference_values,
        label="Reference Function",
        linewidth=3
    )

    approximation_line, = ax.plot(
        x_values,
        approximation_values,
        label="Taylor Approximation",
        linestyle="--",
        linewidth=3
    )

    # Mark selected input
    ax.axvline(
        x=x,
        linestyle=":",
        linewidth=2,
        alpha=0.7,
        label="Selected x"
    )

    ax.set_title(
        f"Taylor Series Approximation - {function}",
        fontsize=18,
        fontweight="bold",
        pad=18
    )

    ax.set_xlabel("x", fontsize=14)
    ax.set_ylabel("Function Value", fontsize=14)

    ax.tick_params(
        axis="both",
        labelsize=12
    )

    ax.legend(fontsize=12)
    ax.grid(True, alpha=0.3)

    # Set initial vertical limits
    combined_values = np.concatenate((
        reference_values,
        approximation_values
    ))

    finite_values = combined_values[
        np.isfinite(combined_values)
    ]

    if len(finite_values) > 0:

        lower = np.percentile(finite_values, 2)
        upper = np.percentile(finite_values, 98)

        if lower == upper:
            lower -= 1
            upper += 1

        padding = (upper - lower) * 0.15

        ax.set_ylim(
            lower - padding,
            upper + padding
        )

    else:
        ax.set_ylim(-5, 5)

    # Save initial graph limits
    initial_xlim = (minimum, maximum)
    initial_ylim = ax.get_ylim()

    ax.set_xlim(initial_xlim)
    ax.set_ylim(initial_ylim)

    # Live graph range indicator
    range_text = tk.StringVar(
        master=parent,
        value=f"X Range: {minimum:.2f} to {maximum:.2f}"
    )

    def update_range_label():

        current_minimum, current_maximum = ax.get_xlim()

        range_text.set(
            f"X Range: {current_minimum:.2f} "
            f"to {current_maximum:.2f}"
        )

    fig.tight_layout(pad=3.0)

    # Embed graph in Tkinter
    canvas = FigureCanvasTkAgg(
        fig,
        master=parent
    )

    canvas.draw()

    # Update graph after changing viewing range
    def update_graph():

        current_minimum, current_maximum = ax.get_xlim()

        (
            new_x,
            new_reference,
            new_approximation
        ) = calculate_graph_values(
            current_minimum,
            current_maximum
        )

        reference_line.set_data(
            new_x,
            new_reference
        )

        approximation_line.set_data(
            new_x,
            new_approximation
        )

        update_range_label()

        # Preserve current zoom and movement
        canvas.draw_idle()

    # Controlled zoom
    def zoom(factor):

        current_xlim = ax.get_xlim()
        current_ylim = ax.get_ylim()

        center_x = (
            current_xlim[0] + current_xlim[1]
        ) / 2

        center_y = (
            current_ylim[0] + current_ylim[1]
        ) / 2

        width = (
            current_xlim[1] - current_xlim[0]
        ) * factor

        height = (
            current_ylim[1] - current_ylim[0]
        ) * factor

        ax.set_xlim(
            center_x - width / 2,
            center_x + width / 2
        )

        ax.set_ylim(
            center_y - height / 2,
            center_y + height / 2
        )

        update_graph()

    def zoom_in():
        zoom(0.8)

    def zoom_out():
        zoom(1.25)

    # Controlled movement
    def move(horizontal, vertical):

        current_xlim = ax.get_xlim()
        current_ylim = ax.get_ylim()

        width = current_xlim[1] - current_xlim[0]
        height = current_ylim[1] - current_ylim[0]

        horizontal_shift = width * 0.15 * horizontal
        vertical_shift = height * 0.15 * vertical

        ax.set_xlim(
            current_xlim[0] + horizontal_shift,
            current_xlim[1] + horizontal_shift
        )

        ax.set_ylim(
            current_ylim[0] + vertical_shift,
            current_ylim[1] + vertical_shift
        )

        update_graph()

    # Reset graph
    def reset_view():

        ax.set_xlim(initial_xlim)
        ax.set_ylim(initial_ylim)

        update_graph()

    # Graph controls
    controls = ttk.LabelFrame(
        parent,
        text="Graph Controls",
        padding=8
    )

    controls.pack(
        side="bottom",
        fill="x",
        pady=5
    )

    # Zoom controls
    ttk.Label(
        controls,
        text="Zoom:"
    ).pack(side="left", padx=5)

    ttk.Button(
        controls,
        text="Zoom In (+)",
        command=zoom_in
    ).pack(side="left", padx=3)

    ttk.Button(
        controls,
        text="Zoom Out (-)",
        command=zoom_out
    ).pack(side="left", padx=3)

    ttk.Separator(
        controls,
        orient="vertical"
    ).pack(side="left", fill="y", padx=8)

    # Movement controls
    ttk.Label(
        controls,
        text="Move:"
    ).pack(side="left", padx=5)

    ttk.Button(
        controls,
        text="← Left",
        command=lambda: move(-1, 0)
    ).pack(side="left", padx=2)

    ttk.Button(
        controls,
        text="→ Right",
        command=lambda: move(1, 0)
    ).pack(side="left", padx=2)

    ttk.Button(
        controls,
        text="↑ Up",
        command=lambda: move(0, 1)
    ).pack(side="left", padx=2)

    ttk.Button(
        controls,
        text="↓ Down",
        command=lambda: move(0, -1)
    ).pack(side="left", padx=2)

    ttk.Separator(
        controls,
        orient="vertical"
    ).pack(side="left", fill="y", padx=8)

    # Reset button
    ttk.Button(
        controls,
        text="Reset View",
        command=reset_view
    ).pack(side="left", padx=5)

    # Current graph range display
    ttk.Label(
        controls,
        textvariable=range_text,
        font=("Arial", 9, "bold")
    ).pack(side="right", padx=10)

    # Display graph
    canvas.get_tk_widget().pack(
        side="top",
        fill="both",
        expand=True
    )

    return canvas
