"""
APPDAET Final Project
Taylor Series Mathematical Explorer

Main application entry point.
"""

import math
import tkinter as tk
from tkinter import ttk, messagebox

from series import (
    calculate_series,
    parse_x_value,
    get_series_formula
)

from plotting import plot_comparison


class TaylorSeriesExplorer:

    def __init__(self, root):
        self.root = root
        self.root.title("Taylor Series Mathematical Explorer")
        self.root.geometry("900x750")
        self.root.resizable(True, True)

        # Input variables
        self.function = tk.StringVar(value="exp")
        self.x_value = tk.StringVar()
        self.center_value = tk.StringVar(value="0")
        self.n_value = tk.StringVar()

        self.create_interface()

    def create_interface(self):

        # Main title
        title = ttk.Label(
            self.root,
            text="TAYLOR SERIES APPROXIMATION",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=15)

        # Input section
        input_frame = ttk.LabelFrame(
            self.root,
            text="Input Parameters",
            padding=15
        )
        input_frame.pack(fill="x", padx=20, pady=10)

        # Function selection
        ttk.Label(
            input_frame,
            text="Select Function:"
        ).grid(row=0, column=0, padx=10, pady=8, sticky="w")

        function_menu = ttk.Combobox(
            input_frame,
            textvariable=self.function,
            values=["exp", "ln", "sin", "cos", "tan", "sinc"],
            state="readonly",
            width=20
        )
        function_menu.grid(row=0, column=1, padx=10, pady=8)

        function_menu.bind(
            "<<ComboboxSelected>>",
            self.update_center
        )

        # Input x
        ttk.Label(
            input_frame,
            text="Input Value (x):"
        ).grid(row=1, column=0, padx=10, pady=8, sticky="w")

        ttk.Entry(
            input_frame,
            textvariable=self.x_value,
            width=23
        ).grid(row=1, column=1, padx=10, pady=8)

        ttk.Label(
            input_frame,
            text="Examples: pi, pi/2, 3*pi/4"
        ).grid(row=1, column=2, padx=10, pady=8, sticky="w")

        # Center of expansion
        ttk.Label(
            input_frame,
            text="Center of Expansion:"
        ).grid(row=2, column=0, padx=10, pady=8, sticky="w")

        ttk.Entry(
            input_frame,
            textvariable=self.center_value,
            width=23,
            state="readonly"
        ).grid(row=2, column=1, padx=10, pady=8)

        # Number of terms
        ttk.Label(
            input_frame,
            text="Number of Terms:"
        ).grid(row=3, column=0, padx=10, pady=8, sticky="w")

        ttk.Entry(
            input_frame,
            textvariable=self.n_value,
            width=23
        ).grid(row=3, column=1, padx=10, pady=8)

        # Buttons
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(
            row=4,
            column=0,
            columnspan=3,
            pady=15
        )

        ttk.Button(
            button_frame,
            text="Calculate Approximation",
            command=self.calculate
        ).pack(side="left", padx=8)

        ttk.Button(
            button_frame,
            text="Show Graph",
            command=self.show_graph
        ).pack(side="left", padx=8)

        # Results section
        result_frame = ttk.LabelFrame(
            self.root,
            text="Results",
            padding=15
        )
        result_frame.pack(fill="x", padx=20, pady=10)

        self.formula_label = ttk.Label(
            result_frame,
            text="Taylor Series Formula will appear here.",
            font=("Arial", 10, "italic"),
            justify="left",
            wraplength=800
        )
        self.formula_label.pack(anchor="w", pady=5)

        self.result_label = ttk.Label(
            result_frame,
            text="Enter your values and click Calculate Approximation.",
            font=("Arial", 11),
            justify="left"
        )
        self.result_label.pack(anchor="w", pady=5)

        # Term contributions and partial sums
        table_frame = ttk.LabelFrame(
            self.root,
            text="Term Contributions / Running Partial Sums",
            padding=10
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        columns = ("term", "contribution", "partial_sum")

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12
        )

        self.table.heading(
            "term",
            text="Term Number"
        )

        self.table.heading(
            "contribution",
            text="Term Contribution"
        )

        self.table.heading(
            "partial_sum",
            text="Running Partial Sum"
        )

        self.table.column(
            "term",
            width=110,
            anchor="center"
        )

        self.table.column(
            "contribution",
            width=300,
            anchor="center"
        )

        self.table.column(
            "partial_sum",
            width=300,
            anchor="center"
        )

        self.table.pack(
            fill="both",
            expand=True
        )

        # Set initial center
        self.update_center()

    def update_center(self, event=None):

        if self.function.get() == "ln":
            self.center_value.set("1")
        else:
            self.center_value.set("0")

    def validate_inputs(self):

        function = self.function.get()

        # Convert decimal or pi expression into a number
        x = parse_x_value(self.x_value.get())

        try:
            n = int(self.n_value.get())

        except ValueError:
            raise ValueError(
                "Please enter a whole number for the number of terms."
            )

        if n < 1:
            raise ValueError(
                "The number of terms must be at least 1."
            )

        # Return values needed by calculation and graphing
        return function, x, n

    def calculate(self):

        try:
            function, x, n = self.validate_inputs()

            # Calculate Taylor series
            terms, partial_sums = calculate_series(
                function,
                x,
                n
            )

            approximation = partial_sums[-1]

            # Calculate reference value
            reference_functions = {
                "exp": math.exp,
                "ln": math.log,
                "sin": math.sin,
                "cos": math.cos,
                "tan": math.tan,
                "sinc": lambda value: (
                    1.0 if value == 0
                    else math.sin(value) / value
                )
            }

            reference = reference_functions[function](x)

            # Calculate absolute error
            absolute_error = abs(
                reference - approximation
            )

            # Display infinite-series formula
            formula = get_series_formula(function)

            self.formula_label.config(
                text=f"Infinite Taylor Series:\n{formula}"
            )

            # Display results
            self.result_label.config(
                text=(
                    f"Function: {function}\n"
                    f"Input x: {x:.10f}\n"
                    f"Center of Expansion: {self.center_value.get()}\n"
                    f"Number of Terms: {n}\n"
                    f"Taylor Approximation: {approximation:.10f}\n"
                    f"Reference Value: {reference:.10f}\n"
                    f"Absolute Error: {absolute_error:.10f}"
                )
            )

            # Clear previous table entries
            for item in self.table.get_children():
                self.table.delete(item)

            # Display individual terms and partial sums
            for index, (term, partial_sum) in enumerate(
                zip(terms, partial_sums),
                start=1
            ):

                self.table.insert(
                    "",
                    "end",
                    values=(
                        index,
                        f"{term:.10f}",
                        f"{partial_sum:.10f}"
                    )
                )

        except (ValueError, OverflowError, ZeroDivisionError) as error:

            messagebox.showerror(
                "Calculation Error",
                str(error)
            )

    def show_graph(self):

        try:
            function, x, n = self.validate_inputs()

            plot_comparison(
                function,
                x,
                n
            )

        except (ValueError, OverflowError, ZeroDivisionError) as error:

            messagebox.showerror(
                "Graph Error",
                str(error)
            )


def main():

    root = tk.Tk()

    TaylorSeriesExplorer(root)

    root.mainloop()


if __name__ == "__main__":
    main()
