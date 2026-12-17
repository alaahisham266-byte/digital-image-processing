import csv
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from metrics import compute_mse, compute_psnr


class ComparisonTab(ttk.Frame):
    """Tab 8: Compare original vs. filtered image using MSE and PSNR."""

    def __init__(self, parent, get_reference=None, get_processed=None, get_info=None):
        super().__init__(parent, padding=12)

        self.get_reference = get_reference
        self.get_processed = get_processed
        self.get_info = get_info

        self.history = []
        self.last_result = None

        self.mse_var = tk.StringVar(value="MSE: -")
        self.psnr_var = tk.StringVar(value="PSNR: -")

        self._build_ui()

    def _build_ui(self):
        # Title
        title = ttk.Label(
            self,
            text="Image Quality Comparison (MSE & PSNR)",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=(6, 14))

        # Top action buttons
        buttons_frame = ttk.Frame(self)
        buttons_frame.pack(fill="x", pady=(0, 12))

        ttk.Button(
            buttons_frame,
            text="Calculate MSE & PSNR",
            command=self.calculate_metrics
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            buttons_frame,
            text="Export TXT Report",
            command=self.export_txt
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons_frame,
            text="Export CSV",
            command=self.export_csv
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons_frame,
            text="Clear Table",
            command=self.clear_history
        ).pack(side="right")

        # Summary cards frame
        summary_frame = ttk.LabelFrame(
            self,
            text="Latest Comparison Result",
            padding=10
        )
        summary_frame.pack(fill="x", pady=(0, 12))

        ttk.Label(
            summary_frame,
            textvariable=self.mse_var,
            font=("Arial", 12, "bold")
        ).pack(side="left", padx=(4, 30))

        ttk.Label(
            summary_frame,
            textvariable=self.psnr_var,
            font=("Arial", 12, "bold")
        ).pack(side="left", padx=4)

        # Comparison history table
        table_frame = ttk.LabelFrame(
            self,
            text="Comparison History",
            padding=8
        )
        table_frame.pack(fill="both", expand=True)

        columns = ("index", "label", "mse", "psnr", "quality")
        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10
        )

        self.table.heading("index", text="#")
        self.table.heading("label", text="Settings / Case")
        self.table.heading("mse", text="MSE")
        self.table.heading("psnr", text="PSNR (dB)")
        self.table.heading("quality", text="Interpretation")

        self.table.column("index", width=45, anchor="center")
        self.table.column("label", width=260, anchor="w")
        self.table.column("mse", width=130, anchor="e")
        self.table.column("psnr", width=130, anchor="e")
        self.table.column("quality", width=220, anchor="w")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )
        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Status bar
        self.status_label = ttk.Label(
            self,
            text="Ready — Apply Median Filter in Tab 1-2 first, then click Calculate.",
            anchor="center"
        )
        self.status_label.pack(fill="x", pady=(10, 0))

    def _get_images(self):
        reference = self.get_reference() if callable(self.get_reference) else None
        processed = self.get_processed() if callable(self.get_processed) else None

        if reference is None:
            messagebox.showwarning(
                "Missing Reference Image",
                "Please select an image in Tab 1-2 first."
            )
            return None, None

        if processed is None:
            messagebox.showwarning(
                "Missing Processed Image",
                "Please apply the Median Filter in Tab 1-2 first."
            )
            return None, None

        return reference, processed

    @staticmethod
    def _interpret_psnr(psnr):
        if psnr == float("inf"):
            return "Identical to original (no error)"
        if psnr >= 40.0:
            return "Very high fidelity"
        if psnr >= 30.0:
            return "Good quality"
        if psnr >= 20.0:
            return "Moderate quality"
        return "Low fidelity / noticeable difference"

    def calculate_metrics(self):
        reference, processed = self._get_images()
        if reference is None or processed is None:
            return

        try:
            mse = compute_mse(reference, processed)
            psnr = compute_psnr(reference, processed, max_val=255.0)
            psnr_display = "inf" if psnr == float("inf") else f"{psnr:.2f}"
            interpretation = self._interpret_psnr(psnr)

            info_text = ""
            if callable(self.get_info):
                info_text = (self.get_info() or "").strip()

            case_label = (
                info_text
                if info_text
                else f"Run #{len(self.history) + 1}"
            )

            record = {
                "index": len(self.history) + 1,
                "label": case_label,
                "mse": round(mse, 4),
                "psnr": "inf" if psnr == float("inf") else round(psnr, 4),
                "interpretation": interpretation,
            }

            self.history.append(record)
            self.last_result = record

            self.mse_var.set(f"MSE: {mse:.4f}  (lower is better)")
            self.psnr_var.set(
                f"PSNR: {psnr_display} dB  (higher is better)"
                if psnr != float("inf")
                else "PSNR: inf (identical images)"
            )

            self.table.insert(
                "",
                "end",
                values=(
                    record["index"],
                    record["label"],
                    f"{mse:.4f}",
                    psnr_display,
                    interpretation,
                )
            )

            self.status_label.config(
                text=f"Calculated successfully — MSE={mse:.4f}, PSNR={psnr_display}"
            )

        except Exception as error:
            self.status_label.config(text="Calculation failed")
            messagebox.showerror("Calculation Error", str(error))

    def clear_history(self):
        self.history.clear()
        self.last_result = None
        for row in self.table.get_children():
            self.table.delete(row)
        self.mse_var.set("MSE: -")
        self.psnr_var.set("PSNR: -")
        self.status_label.config(text="Comparison history cleared.")

    def export_txt(self):
        if not self.history:
            messagebox.showwarning(
                "No Data",
                "Please calculate MSE and PSNR at least once before exporting."
            )
            return

        path = filedialog.asksaveasfilename(
            title="Save Comparison Report",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt")],
            initialfile="comparison_metrics.txt"
        )
        if not path:
            return

        try:
            lines = [
                "Image Denoising Quality Comparison (MSE & PSNR)",
                "=" * 52,
                "",
            ]
            for item in self.history:
                lines.append(
                    f"#{item['index']} | {item['label']} | "
                    f"MSE: {item['mse']} | PSNR: {item['psnr']} dB | "
                    f"{item['interpretation']}"
                )

            Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.status_label.config(text=f"Report saved to {Path(path).name}")
            messagebox.showinfo("Exported", "TXT report saved successfully!")

        except Exception as error:
            messagebox.showerror("Export Error", str(error))

    def export_csv(self):
        if not self.history:
            messagebox.showwarning(
                "No Data",
                "Please calculate MSE and PSNR at least once before exporting."
            )
            return

        path = filedialog.asksaveasfilename(
            title="Save Comparison CSV",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="comparison_metrics.csv"
        )
        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(
                    f,
                    fieldnames=["index", "label", "mse", "psnr", "interpretation"]
                )
                writer.writeheader()
                writer.writerows(self.history)

            self.status_label.config(text=f"CSV saved to {Path(path).name}")
            messagebox.showinfo("Exported", "CSV file saved successfully!")

        except Exception as error:
            messagebox.showerror("Export Error", str(error))


if __name__ == "__main__":
    import numpy as np

    root = tk.Tk()
    root.title("ComparisonTab Preview")
    root.geometry("900x550")

    clean_demo = np.full((100, 100), 120, dtype=np.uint8)
    filtered_demo = clean_demo.copy()
    filtered_demo[10:20, 10:20] = 125

    tab = ComparisonTab(
        root,
        get_reference=lambda: clean_demo,
        get_processed=lambda: filtered_demo,
        get_info=lambda: "Demo | Noise 5% | Kernel 3x3"
    )
    tab.pack(fill="both", expand=True)
    root.mainloop()