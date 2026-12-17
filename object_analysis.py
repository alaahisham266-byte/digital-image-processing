import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import numpy as np
import csv


# 1. Object Analysis
def analyze_objects(watershed_result):

    if watershed_result is None:
        messagebox.showerror(
            "Error",
            "Please apply Watershed first."
        )
        return None

    if not isinstance(watershed_result, np.ndarray):
        messagebox.showerror(
            "Error",
            "Invalid Watershed result."
        )
        return None

    if watershed_result.ndim != 2:
        messagebox.showerror(
            "Error",
            "Watershed result must be a 2D Label Matrix."
        )
        return None

    objects = []

    labels = np.unique(watershed_result)

    for label in labels:

        if label > 1:

            mask = (watershed_result == label)

            area = np.sum(mask)

            # Match member 7's small-region filter
            if area < 50:
                continue

            rows, cols = np.where(mask)

            if len(rows) == 0:
                continue

            x = np.min(cols)
            y = np.min(rows)

            width = np.max(cols) - np.min(cols) + 1
            height = np.max(rows) - np.min(rows) + 1

            object_data = {
                "id": int(label),
                "x": int(x),
                "y": int(y),
                "width": int(width),
                "height": int(height),
                "area": int(area)
            }

            objects.append(object_data)

    return objects


# 2. Summary
def calculate_summary(objects):

    if not objects:
        return {
            "object_count": 0,
            "total_area": 0,
            "average_area": 0,
            "largest_area": 0,
            "smallest_area": 0
        }

    areas = [obj["area"] for obj in objects]

    object_count = len(objects)
    total_area = sum(areas)
    average_area = total_area / object_count
    largest_area = max(areas)
    smallest_area = min(areas)

    return {
        "object_count": object_count,
        "total_area": total_area,
        "average_area": average_area,
        "largest_area": largest_area,
        "smallest_area": smallest_area
    }


# 3. Create Object Analysis Tab
def create_analysis_tab(notebook, tab7):

    analysis_tab = ttk.Frame(notebook)

    objects = []
    summary = {}

    # Table
    table = ttk.Treeview(
        analysis_tab,
        columns=("ID", "X", "Y", "Width", "Height", "Area"),
        show="headings"
    )

    table.heading("ID", text="Object ID")
    table.heading("X", text="X")
    table.heading("Y", text="Y")
    table.heading("Width", text="Width")
    table.heading("Height", text="Height")
    table.heading("Area", text="Area")

    table.pack(fill="both", expand=True, padx=10, pady=10)

    # Summary Label
    summary_label = ttk.Label(
        analysis_tab,
        text="No analysis performed yet.",
        justify="left"
    )
    summary_label.pack(padx=10, pady=10)

    # Display Objects
    def display_objects(objects):
        for item in table.get_children():
            table.delete(item)

        for obj in objects:
            table.insert(
                "",
                "end",
                values=(
                    obj["id"],
                    obj["x"],
                    obj["y"],
                    obj["width"],
                    obj["height"],
                    obj["area"]
                )
            )

    # Display Summary
    def display_summary(summary):
        summary_text = (
            f"Number of Objects: {summary['object_count']}\n"
            f"Total Area: {summary['total_area']}\n"
            f"Average Area: {summary['average_area']:.2f}\n"
            f"Largest Area: {summary['largest_area']}\n"
            f"Smallest Area: {summary['smallest_area']}"
        )
        summary_label.config(text=summary_text)

    # Analyze Button Function
    def run_analysis():
        nonlocal objects, summary

        watershed_result = getattr(
            tab7,
            "watershed_result",
            None
        )

        new_objects = analyze_objects(watershed_result)

        if new_objects is None:
            return

        objects = new_objects
        display_objects(objects)

        summary = calculate_summary(objects)
        display_summary(summary)

        if not objects:
            messagebox.showinfo(
                "Analysis",
                "No objects were found."
            )

    # Export CSV
    def export_csv():
        if not objects:
            messagebox.showwarning(
                "Warning",
                "Please analyze objects first."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not file_path:
            return

        try:
            with open(
                file_path,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "id",
                        "x",
                        "y",
                        "width",
                        "height",
                        "area"
                    ]
                )

                writer.writeheader()
                writer.writerows(objects)

            messagebox.showinfo(
                "Success",
                "Objects data exported successfully."
            )

        except Exception as error:
            messagebox.showerror(
                "Export Error",
                str(error)
            )

    # Export Summary
    def export_summary():
        if not summary:
            messagebox.showwarning(
                "Warning",
                "Please analyze objects first."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")]
        )

        if not file_path:
            return

        try:
            with open(
                file_path,
                "w",
                encoding="utf-8"
            ) as file:

                file.write("Object Analysis Summary\n")
                file.write("=======================\n\n")

                for key, value in summary.items():
                    file.write(f"{key}: {value}\n")

            messagebox.showinfo(
                "Success",
                "Summary exported successfully."
            )

        except Exception as error:
            messagebox.showerror(
                "Export Error",
                str(error)
            )

    # Buttons
    analyze_button = tk.Button(
        analysis_tab,
        text="Analyze Objects",
        command=run_analysis
    )
    analyze_button.pack(pady=5)

    export_csv_button = tk.Button(
        analysis_tab,
        text="Export Objects CSV",
        command=export_csv
    )
    export_csv_button.pack(pady=5)

    export_summary_button = tk.Button(
        analysis_tab,
        text="Export Summary",
        command=export_summary
    )
    export_summary_button.pack(pady=5)

    return analysis_tab
