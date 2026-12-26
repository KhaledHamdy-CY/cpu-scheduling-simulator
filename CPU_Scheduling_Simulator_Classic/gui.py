import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from process import Process
from algorithms import (fcfs, sjf_non_preemptive, srtf,
                        priority_non_preemptive, priority_preemptive, round_robin)


class SchedulerApp:
    BG = "#eef2f7"
    CARD = "#ffffff"
    BLUE = "#2457a7"
    DARK = "#172b4d"
    MUTED = "#5b6b82"

    def __init__(self, root):
        self.root = root
        self.root.title("CPU Scheduling Simulator")
        self.root.geometry("1180x780")
        self.root.minsize(980, 680)
        self.root.configure(bg=self.BG)
        self.processes = []
        self.results = []
        self.chart = []
        self.last_algorithm = ""
        self.last_context_switch = 0
        self.algorithms = {
            "FCFS": fcfs,
            "SJF Non-Preemptive": sjf_non_preemptive,
            "SRTF": srtf,
            "Priority Non-Preemptive": priority_non_preemptive,
            "Priority Preemptive": priority_preemptive,
            "Round Robin": round_robin,
        }
        self.setup_style()
        self.build_screen()

    def setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=self.BG)
        style.configure("Card.TLabelframe", background=self.CARD, padding=12)
        style.configure("Card.TLabelframe.Label", background=self.CARD,
                        foreground=self.DARK, font=("Segoe UI", 10, "bold"))
        style.configure("TLabel", background=self.BG, foreground=self.DARK,
                        font=("Segoe UI", 10))
        style.configure("Title.TLabel", background=self.BLUE, foreground="white",
                        font=("Segoe UI", 18, "bold"), padding=16)
        style.configure("TButton", font=("Segoe UI", 9, "bold"), padding=(10, 7))
        style.configure("Accent.TButton", background=self.BLUE, foreground="white")
        style.map("Accent.TButton", background=[("active", "#194681")])
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 9),
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), padding=7)
        style.configure("TNotebook", background=self.BG)
        style.configure("TNotebook.Tab", padding=(18, 9), font=("Segoe UI", 10, "bold"))

    def build_screen(self):
        ttk.Label(self.root, text="CPU SCHEDULING SIMULATOR", style="Title.TLabel").pack(fill="x")
        ttk.Label(self.root, text="Manage processes, simulate scheduling algorithms, and compare performance.",
                  foreground=self.MUTED).pack(anchor="w", padx=18, pady=(8, 2))
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=15, pady=12)
        self.process_tab = ttk.Frame(self.tabs)
        self.sim_tab = ttk.Frame(self.tabs)
        self.compare_tab = ttk.Frame(self.tabs)
        self.tabs.add(self.process_tab, text="  Processes  ")
        self.tabs.add(self.sim_tab, text="  Simulation  ")
        self.tabs.add(self.compare_tab, text="  Comparison  ")
        self.build_process_tab()
        self.build_sim_tab()
        self.build_compare_tab()

    def make_tree(self, parent, columns, height=12):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True, padx=14, pady=8)
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
        ybar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=ybar.set)
        tree.pack(side="left", fill="both", expand=True)
        ybar.pack(side="right", fill="y")
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=105, anchor="center")
        return tree

    def build_process_tab(self):
        box = ttk.LabelFrame(self.process_tab, text="Process Information", style="Card.TLabelframe")
        box.pack(fill="x", padx=14, pady=14)
        self.entries = {}
        fields = (("PID", 13), ("Arrival", 12), ("Burst", 12), ("Priority", 12))
        for col, (name, width) in enumerate(fields):
            ttk.Label(box, text=name).grid(row=0, column=col, padx=7, sticky="w")
            entry = ttk.Entry(box, width=width)
            entry.grid(row=1, column=col, padx=7, pady=(4, 8), sticky="ew")
            self.entries[name] = entry
        buttons = (("Add Process", self.add_process), ("Update Selected", self.update_process),
                   ("Delete Selected", self.delete_process), ("Delete All", self.delete_all))
        for col, (label, command) in enumerate(buttons, start=4):
            ttk.Button(box, text=label, command=command).grid(row=1, column=col, padx=4)
        self.table = self.make_tree(self.process_tab, ("PID", "Arrival", "Burst", "Priority"), 14)
        self.table.bind("<<TreeviewSelect>>", self.select_process)
        ttk.Label(self.process_tab, text="Priority rule: a smaller number means a higher priority.",
                  foreground=self.MUTED).pack(anchor="w", padx=18, pady=(0, 8))

    def build_sim_tab(self):
        box = ttk.LabelFrame(self.sim_tab, text="Simulation Settings", style="Card.TLabelframe")
        box.pack(fill="x", padx=14, pady=14)
        self.algorithm = tk.StringVar(value="FCFS")
        self.quantum = tk.StringVar(value="2")
        self.context_switch = tk.StringVar(value="0")
        ttk.Label(box, text="Algorithm").grid(row=0, column=0, padx=6, sticky="w")
        ttk.Combobox(box, textvariable=self.algorithm, values=list(self.algorithms),
                     state="readonly", width=27).grid(row=1, column=0, padx=6, pady=5)
        ttk.Label(box, text="Time Quantum (RR)").grid(row=0, column=1, padx=6, sticky="w")
        ttk.Entry(box, textvariable=self.quantum, width=12).grid(row=1, column=1, padx=6, pady=5)
        ttk.Label(box, text="Context Switch Time").grid(row=0, column=2, padx=6, sticky="w")
        ttk.Entry(box, textvariable=self.context_switch, width=12).grid(row=1, column=2, padx=6, pady=5)
        ttk.Button(box, text="Run Simulation", style="Accent.TButton",
                   command=self.run_simulation).grid(row=1, column=3, padx=12)
        ttk.Button(box, text="Export CSV", command=self.export_csv).grid(row=1, column=4, padx=4)
        ttk.Button(box, text="Export PDF", command=self.export_pdf).grid(row=1, column=5, padx=4)

        ttk.Label(self.sim_tab, text="Process Metrics", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=17)
        cols = ("PID", "AT", "BT", "Priority", "CT", "TAT", "WT", "RT")
        self.result_table = self.make_tree(self.sim_tab, cols, 7)
        self.summary = ttk.Label(self.sim_tab, text="Run an algorithm to see its results.",
                                 font=("Segoe UI", 10, "bold"), foreground=self.BLUE)
        self.summary.pack(anchor="w", padx=18, pady=5)
        ttk.Label(self.sim_tab, text="Gantt Chart", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=17, pady=(7, 0))
        chart_frame = ttk.Frame(self.sim_tab)
        chart_frame.pack(fill="x", padx=14, pady=8)
        self.gantt = tk.Canvas(chart_frame, height=145, bg="white", highlightthickness=1,
                               highlightbackground="#cbd5e1")
        self.gantt.pack(side="top", fill="x", expand=True)
        self.gantt_scroll = ttk.Scrollbar(chart_frame, orient="horizontal", command=self.gantt.xview)
        self.gantt.configure(xscrollcommand=self.gantt_scroll.set)
        self.gantt_scroll.pack(side="bottom", fill="x")

    def build_compare_tab(self):
        top = ttk.Frame(self.compare_tab)
        top.pack(fill="x", padx=14, pady=14)
        ttk.Label(top, text="Compare all six algorithms using the current process list and settings.").pack(side="left")
        ttk.Button(top, text="Compare All Algorithms", style="Accent.TButton",
                   command=self.compare).pack(side="right")
        self.compare_table = self.make_tree(self.compare_tab,
            ("Algorithm", "Average Waiting", "Average Turnaround", "Average Response"), 14)

    def read_form(self):
        pid = self.entries["PID"].get().strip()
        arrival = int(self.entries["Arrival"].get())
        burst = int(self.entries["Burst"].get())
        priority = int(self.entries["Priority"].get())
        if not pid or arrival < 0 or burst <= 0:
            raise ValueError("PID is required, arrival must be >= 0, and burst must be > 0.")
        return pid, arrival, burst, priority

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, "end")

    def clear_results(self):
        self.results, self.chart, self.last_algorithm = [], [], ""
        self.result_table.delete(*self.result_table.get_children())
        self.compare_table.delete(*self.compare_table.get_children())
        self.gantt.delete("all")
        self.gantt.configure(scrollregion=(0, 0, 1, 145))
        self.summary.configure(text="Run an algorithm to see its results.")

    def add_process(self):
        try:
            values = self.read_form()
            if any(p.pid == values[0] for p in self.processes):
                raise ValueError("This PID already exists.")
            p = Process(*values)
            self.processes.append(p)
            self.table.insert("", "end", iid=p.pid, values=values)
            self.clear_form()
            self.clear_results()
        except ValueError as error:
            messagebox.showerror("Invalid Process", str(error) or "Enter whole numbers in all fields.")

    def select_process(self, event=None):
        selected = self.table.selection()
        if not selected:
            return
        values = self.table.item(selected[0], "values")
        for name, value in zip(self.entries, values):
            self.entries[name].delete(0, "end")
            self.entries[name].insert(0, value)

    def update_process(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Select Process", "Select a process to update first.")
            return
        try:
            values = self.read_form()
            old_pid = selected[0]
            if any(p.pid == values[0] and p.pid != old_pid for p in self.processes):
                raise ValueError("This PID already exists.")
            updated = Process(*values)
            position = next(i for i, p in enumerate(self.processes) if p.pid == old_pid)
            self.processes[position] = updated
            self.table.delete(old_pid)
            self.table.insert("", position, iid=updated.pid, values=values)
            self.clear_form()
            self.clear_results()
        except ValueError as error:
            messagebox.showerror("Invalid Process", str(error) or "Enter valid whole numbers.")

    def delete_process(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Select Process", "Select a process to delete first.")
            return
        pid = selected[0]
        self.processes = [p for p in self.processes if p.pid != pid]
        self.table.delete(pid)
        self.clear_form()
        self.clear_results()

    def delete_all(self):
        if not self.processes:
            return
        if messagebox.askyesno("Delete All", "Are you sure you want to delete all processes?"):
            self.processes.clear()
            self.table.delete(*self.table.get_children())
            self.clear_form()
            self.clear_results()

    def read_settings(self):
        quantum = int(self.quantum.get())
        switch_time = int(self.context_switch.get())
        if quantum <= 0:
            raise ValueError("Time quantum must be a positive integer.")
        if switch_time < 0:
            raise ValueError("Context switch time cannot be negative.")
        return quantum, switch_time

    def run_algorithm(self, name):
        quantum, switch_time = self.read_settings()
        if name == "Round Robin":
            return self.algorithms[name](self.processes, quantum, switch_time)
        return self.algorithms[name](self.processes, switch_time)

    def run_simulation(self):
        if not self.processes:
            messagebox.showwarning("Missing Data", "Add at least one process first.")
            return
        try:
            name = self.algorithm.get()
            self.results, self.chart = self.run_algorithm(name)
            self.last_algorithm = name
            self.last_context_switch = int(self.context_switch.get())
            self.show_results()
        except (ValueError, TypeError) as error:
            messagebox.showerror("Simulation Error", str(error))

    def show_results(self):
        self.result_table.delete(*self.result_table.get_children())
        for p in self.results:
            self.result_table.insert("", "end", values=(p.pid, p.arrival_time, p.burst_time,
                p.priority, p.completion_time, p.turnaround_time, p.waiting_time, p.response_time))
        count = len(self.results)
        avg = lambda key: sum(getattr(p, key) for p in self.results) / count
        self.summary.configure(text=(f"{self.last_algorithm}  |  Avg WT: {avg('waiting_time'):.2f}  |  "
            f"Avg TAT: {avg('turnaround_time'):.2f}  |  Avg RT: {avg('response_time'):.2f}  |  "
            f"Context Switch: {self.last_context_switch}"))
        self.draw_gantt()

    def draw_gantt(self):
        self.gantt.delete("all")
        if not self.chart:
            return
        total = max(end for _, _, end in self.chart)
        scale = max(28, min(55, 1050 / max(total, 1)))
        left, width = 30, max(1100, total * scale + 80)
        self.gantt.configure(scrollregion=(0, 0, width, 145))
        palette = ["#b9d7f5", "#bfe5d0", "#f7d6a6", "#d7c8f2", "#f3c4ce", "#c8dce5"]
        colors = {}
        for label, start, end in self.chart:
            x1, x2 = left + start * scale, left + end * scale
            if label == "IDLE":
                fill = "#e5e7eb"
            elif label == "CS":
                fill = "#f4b183"
            else:
                if label not in colors:
                    colors[label] = palette[len(colors) % len(palette)]
                fill = colors[label]
            self.gantt.create_rectangle(x1, 35, x2, 82, fill=fill, outline="#344054", width=1)
            self.gantt.create_text((x1 + x2) / 2, 58, text=label, font=("Segoe UI", 9, "bold"))
            self.gantt.create_text(x1, 101, text=str(start), anchor="n", font=("Segoe UI", 8))
        self.gantt.create_text(left + total * scale, 101, text=str(total), anchor="n", font=("Segoe UI", 8))
        self.gantt.create_text(left, 16, text="CPU timeline", anchor="w", fill=self.MUTED)

    def compare(self):
        if not self.processes:
            messagebox.showwarning("Missing Data", "Add at least one process first.")
            return
        try:
            self.compare_table.delete(*self.compare_table.get_children())
            for name in self.algorithms:
                jobs, _ = self.run_algorithm(name)
                count = len(jobs)
                values = [sum(getattr(p, key) for p in jobs) / count
                          for key in ("waiting_time", "turnaround_time", "response_time")]
                self.compare_table.insert("", "end", values=(name, *(f"{v:.2f}" for v in values)))
        except (ValueError, TypeError) as error:
            messagebox.showerror("Comparison Error", str(error))

    def export_csv(self):
        if not self.results:
            messagebox.showwarning("No Results", "Run a simulation before exporting.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")], initialfile="scheduling_results.csv")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(["Algorithm", self.last_algorithm])
                writer.writerow(["Context Switch Time", self.last_context_switch])
                writer.writerow([])
                writer.writerow(["PID", "Arrival", "Burst", "Priority", "Completion", "Turnaround", "Waiting", "Response"])
                for p in self.results:
                    writer.writerow([p.pid, p.arrival_time, p.burst_time, p.priority,
                                     p.completion_time, p.turnaround_time, p.waiting_time, p.response_time])
                writer.writerow([])
                writer.writerow(["Gantt Label", "Start", "End"])
                writer.writerows(self.chart)
            messagebox.showinfo("Export Complete", "CSV report saved successfully.")
        except OSError as error:
            messagebox.showerror("Export Error", str(error))

    def export_pdf(self):
        if not self.results:
            messagebox.showwarning("No Results", "Run a simulation before exporting.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")], initialfile="scheduling_results.pdf")
        if not path:
            return
        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet
            styles = getSampleStyleSheet()
            doc = SimpleDocTemplate(path, pagesize=landscape(A4))
            story = [Paragraph("CPU Scheduling Simulation Report", styles["Title"]), Spacer(1, 10),
                     Paragraph(f"Algorithm: {self.last_algorithm} | Context Switch Time: {self.last_context_switch}", styles["Normal"]),
                     Spacer(1, 12)]
            data = [["PID", "AT", "BT", "Priority", "CT", "TAT", "WT", "RT"]]
            for p in self.results:
                data.append([p.pid, p.arrival_time, p.burst_time, p.priority, p.completion_time,
                             p.turnaround_time, p.waiting_time, p.response_time])
            table = Table(data, repeatRows=1)
            table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2457a7")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f7")]),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("PADDING", (0, 0), (-1, -1), 7)]))
            story.extend([table, Spacer(1, 14), Paragraph("Gantt Chart Timeline", styles["Heading2"])])
            gantt_data = [["Interval", "Start", "End"]] + [[label, start, end] for label, start, end in self.chart]
            gantt_table = Table(gantt_data, repeatRows=1)
            gantt_table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2457a7")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("PADDING", (0, 0), (-1, -1), 5)]))
            story.append(gantt_table)
            doc.build(story)
            messagebox.showinfo("Export Complete", "PDF report saved successfully.")
        except ImportError:
            messagebox.showerror("Missing Library", "PDF export needs ReportLab. Install it with: pip install reportlab")
        except Exception as error:
            messagebox.showerror("Export Error", str(error))


if __name__ == "__main__":
    root = tk.Tk()
    app = SchedulerApp(root)
    root.mainloop()
