
"""
APPDAET Final Project
Taylor Series Mathematical Explorer

Main application entry point.
"""

import ast
import math
import operator
import tkinter as tk
from tkinter import ttk, messagebox
import sympy as sp
import textwrap

from series import calculate_series, get_series_expression
from plotting import plot_comparison


# Safely evaluate mathematical input such as pi, pi/2, and 2*pi.
def evaluate_input(expression):
    allowed_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow
    }

    def evaluate_node(node):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value

        elif isinstance(node, ast.Name):
            if node.id == "pi":
                return math.pi

        elif isinstance(node, ast.BinOp):
            operation = allowed_operators.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported mathematical operation.")

            return operation(
                evaluate_node(node.left),
                evaluate_node(node.right)
            )

        elif isinstance(node, ast.UnaryOp):
            value = evaluate_node(node.operand)

            if isinstance(node.op, ast.USub):
                return -value
            elif isinstance(node.op, ast.UAdd):
                return value

        raise ValueError(
            "Use numbers and basic operations only. "
            "You may also use pi."
        )

    try:
        parsed = ast.parse(expression.strip(), mode="eval")
        result = evaluate_node(parsed.body)
        return float(result)

    except (SyntaxError, ZeroDivisionError, OverflowError):
        raise ValueError(
            "Invalid input. Examples: 2, pi, pi/2, or 2*pi."
        )


# Convert mathematical input into an exact SymPy expression.
def symbolic_input(expression):
    parsed = ast.parse(expression.strip(), mode="eval")

    def convert(node):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, int):
                return sp.Integer(node.value)
            elif isinstance(node.value, float):
                return sp.Float(node.value)

        elif isinstance(node, ast.Name):
            if node.id == "pi":
                return sp.pi

        elif isinstance(node, ast.BinOp):
            left = convert(node.left)
            right = convert(node.right)

            if isinstance(node.op, ast.Add):
                return left + right
            elif isinstance(node.op, ast.Sub):
                return left - right
            elif isinstance(node.op, ast.Mult):
                return left * right
            elif isinstance(node.op, ast.Div):
                return left / right
            elif isinstance(node.op, ast.Pow):
                return left ** right

        elif isinstance(node, ast.UnaryOp):
            value = convert(node.operand)

            if isinstance(node.op, ast.USub):
                return -value
            elif isinstance(node.op, ast.UAdd):
                return value

        raise ValueError("Invalid symbolic input.")

    return convert(parsed.body)

class TaylorSeriesExplorer:

    def __init__(self, root):

        self.root = root
        self.root.title("Taylor Series Mathematical Explorer")
        self.root.geometry("1050x900")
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
            font=("Arial", 20, "bold")
        )

        title.grid(
            row=0,
            column=0,
            columnspan=2,
            pady=15
        )

        # Main two-column layout
        self.root.grid_rowconfigure(1, weight=1)

        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=3)

        # LEFT PANEL
        left_frame = ttk.Frame(self.root, padding=10)

        left_frame.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        # RIGHT PANEL - GRAPH
        graph_frame = ttk.LabelFrame(
            self.root,
            text="Interactive Graph Visualization",
            padding=10
        )

        graph_frame.grid(
            row=1,
            column=1,
            sticky="nsew",
            padx=10,
            pady=10
        )

        self.graph_frame = graph_frame

        # INPUT PARAMETERS
        input_frame = ttk.LabelFrame(
            left_frame,
            text="Input Parameters",
            padding=12
        )

        input_frame.pack(
            fill="x",
            pady=8
        )

        ttk.Label(
            input_frame,
            text="Select Function:"
        ).grid(row=0, column=0, sticky="w", pady=6)

        function_menu = ttk.Combobox(
            input_frame,
            textvariable=self.function,
            values=["exp", "ln", "sin", "cos", "tan", "sinc"],
            state="readonly",
            width=15
        )

        function_menu.grid(row=0, column=1, padx=5, pady=6)

        function_menu.bind(
            "<<ComboboxSelected>>",
            self.update_center
        )

        ttk.Label(
            input_frame,
            text="Input Value (x):"
        ).grid(row=1, column=0, sticky="w", pady=6)

        ttk.Entry(
            input_frame,
            textvariable=self.x_value,
            width=18
        ).grid(row=1, column=1, padx=5, pady=6)

        ttk.Label(
            input_frame,
            text="Center of Expansion:"
        ).grid(row=2, column=0, sticky="w", pady=6)

        ttk.Entry(
            input_frame,
            textvariable=self.center_value,
            width=18,
            state="readonly"
        ).grid(row=2, column=1, padx=5, pady=6)

        ttk.Label(
            input_frame,
            text="Number of Terms:"
        ).grid(row=3, column=0, sticky="w", pady=6)

        ttk.Entry(
            input_frame,
            textvariable=self.n_value,
            width=18
        ).grid(row=3, column=1, padx=5, pady=6)

        ttk.Label(
            input_frame,
            text="Examples: pi, pi/2, 2*pi",
            font=("Arial", 8)
        ).grid(
            row=4,
            column=0,
            columnspan=2,
            sticky="w",
            pady=5
        )

        button_frame = ttk.Frame(input_frame)

        button_frame.grid(
            row=5,
            column=0,
            columnspan=2,
            pady=10
        )

        ttk.Button(
            button_frame,
            text="Calculate",
            command=self.calculate
        ).pack(
            side="left",
            padx=4
        )

        ttk.Button(
            button_frame,
            text="Show Graph",
            command=self.show_graph
        ).pack(
            side="left",
            padx=4
        )

        # RESULTS
        result_frame = ttk.LabelFrame(
            left_frame,
            text="Results",
            padding=10
        )

        result_frame.pack(
            fill="x",
            pady=8
        )

        self.result_label = ttk.Label(
            result_frame,
            text="Enter your values and click Calculate.",
            font=("Arial", 9),
            justify="left",
            wraplength=400
        )

        self.result_label.pack(
            anchor="w"
        )

        # TAYLOR SERIES EXPRESSION
        self.series_label = ttk.Label(
            result_frame,
            text="Taylor Series:",
            font=("Arial", 9),
            justify="left",
            wraplength=400
        )

        self.series_label.pack(
            anchor="w",
            pady=8
        )

        # TERM CONTRIBUTIONS TABLE
        table_frame = ttk.LabelFrame(
            left_frame,
            text="Term Contributions",
            padding=8
        )

        table_frame.pack(
            fill="both",
            expand=True,
            pady=8
        )

        columns = (
            "term",
            "contribution",
            "partial_sum"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10
        )

        self.table.heading(
            "term",
            text="Term"
        )

        self.table.heading(
            "contribution",
            text="Contribution"
        )

        self.table.heading(
            "partial_sum",
            text="Partial Sum"
        )

        self.table.column(
            "term",
            width=55,
            anchor="center"
        )

        self.table.column(
            "contribution",
            width=135,
            anchor="center"
        )

        self.table.column(
            "partial_sum",
            width=135,
            anchor="center"
        )

        self.table.pack(
            fill="both",
            expand=True
        )

        # INITIAL CENTER OF EXPANSION
        self.update_center()

    def update_center(self, event=None):

        if self.function.get() == "ln":
            self.center_value.set("1")
        else:
            self.center_value.set("0")

    def validate_inputs(self):

        function = self.function.get()
        original_x = self.x_value.get()

        try:
            x = evaluate_input(original_x)
            n = int(self.n_value.get())

        except ValueError as error:
            raise ValueError(str(error))

        if not math.isfinite(x):
            raise ValueError("The value of x must be finite.")

        # Allowed number of terms
        term_limits = {
            "exp": (1, 100),
            "ln": (1, 100),
            "sin": (1, 100),
            "cos": (1, 100),
            "tan": (1, 100),
            "sinc": (1, 100)
        }

        minimum_terms, maximum_terms = term_limits[function]

        if not minimum_terms <= n <= maximum_terms:
            raise ValueError(
                f"The number of terms for {function} "
                f"must be between {minimum_terms} "
                f"and {maximum_terms}."
            )

        if function == "ln" and x <= 0:
            raise ValueError(
                "The natural logarithm requires x > 0."
            )

        return function, x, n, original_x

    def calculate(self):

        try:
            function, x, n, original_x = self.validate_inputs()

            # Calculate Taylor series
            terms, partial_sums = calculate_series(
                function,
                x,
                n
            )

            approximation = partial_sums[-1]

            # Reference functions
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
            absolute_error = abs(reference - approximation)

            # Display numerical results
            self.result_label.config(
                text=(
                    f"Function: {function}\n"
                    f"Input x: {original_x} ({x:.10f})\n"
                    f"Center of Expansion: {self.center_value.get()}\n"
                    f"Number of Terms: {n}\n"
                    f"Taylor Approximation: {approximation:.10f}\n"
                    f"Reference Value: {reference:.10f}\n"
                    f"Absolute Error: {absolute_error:.10f}"
                )
            )

            # Display symbolic Taylor series
            display_terms = min(n, 5)

            expression = get_series_expression(function, display_terms)

            symbol = sp.Symbol("x")
            selected_input = symbolic_input(original_x)

            symbolic_expression = sp.sympify(expression)

            substituted_expression = symbolic_expression.subs(
                symbol,
                selected_input
            )

            substituted_expression = sp.simplify(substituted_expression)

            # Add a note if there are more terms than displayed
            more_terms = (
                f"\n... ({n - display_terms} more terms not shown)"
                if n > display_terms else ""
            )

            self.series_label.config(
                text=(
                    f"Taylor Series (first {display_terms} terms):\n"
                    f"{expression}{more_terms}\n\n"
                    f"Substituting x = {original_x}:\n"
                    f"{sp.sstr(substituted_expression)}"
                )
            )

            # Convert selected input into an exact symbolic expression
            symbol = sp.Symbol("x")

            selected_input = symbolic_input(original_x)

            # Substitute the selected input into the Taylor polynomial
            symbolic_expression = sp.sympify(expression)

            substituted_expression = symbolic_expression.subs(
                symbol,
                selected_input
            )

            substituted_expression = sp.simplify(
                substituted_expression
            )

            # Format both expressions
            general_series = textwrap.fill(
                sp.sstr(sp.sympify(expression)),
                width=28
            )

            substituted_series = textwrap.fill(
                sp.sstr(substituted_expression),
                width=28
            )

            self.series_label.config(
                text=(
                    f"Taylor Series:\n"
                    f"{general_series}\n\n"
                    f"Substituting x = {original_x}:\n"
                    f"{substituted_series}"
                ),
                font=("Consolas", 9),
                wraplength=430,
                justify="left"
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
                "Invalid Input",
                str(error)
            )

    def show_graph(self):

        try:
            function, x, n, original_x = self.validate_inputs()

            plot_comparison(
                self.graph_frame,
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
