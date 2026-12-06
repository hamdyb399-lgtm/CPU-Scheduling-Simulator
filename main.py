
import customtkinter as ctk
from tkinter import ttk, messagebox
from scheduler import fcfs, sjn, round_robin
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.patches import Rectangle

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#0B1120"
PANEL = "#111C30"
CARD = "#17243A"
BLUE = "#3478F6"
GREEN = "#16A085"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"


class SchedulerApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("CPU SCHEDULER PRO | Advanced Dashboard")
        self.geometry("1500x900")
        self.minsize(1150, 750)
        self.configure(fg_color=BG)

        self.processes = []
        self.process_number = 1

        self.create_interface()

    def create_interface(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_dashboard()

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self, width=270, fg_color=PANEL, corner_radius=18
        )
        self.sidebar.grid(
            row=0, column=0, sticky="nsew", padx=(12, 6), pady=12
        )
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="CPU SCHEDULER",
            font=("Arial", 25, "bold"),
            text_color=TEXT
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="PRO MANAGEMENT SYSTEM",
            font=("Arial", 10, "bold"),
            text_color=BLUE
        ).pack(pady=(0, 30))

        ctk.CTkLabel(
            self.sidebar,
            text="PROCESS MANAGEMENT",
            font=("Arial", 14, "bold"),
            text_color=MUTED
        ).pack(padx=20, anchor="w", pady=(5, 12))

        self.arrival_entry = ctk.CTkEntry(
            self.sidebar,
            height=42,
            placeholder_text="Arrival Time",
            corner_radius=10
        )
        self.arrival_entry.pack(padx=18, pady=7, fill="x")

        self.burst_entry = ctk.CTkEntry(
            self.sidebar,
            height=42,
            placeholder_text="Burst Time",
            corner_radius=10
        )
        self.burst_entry.pack(padx=18, pady=7, fill="x")

        ctk.CTkButton(
            self.sidebar,
            text="+ Add Process",
            height=42,
            fg_color=BLUE,
            hover_color="#245CC5",
            command=self.add_process
        ).pack(padx=18, pady=10, fill="x")

        ctk.CTkButton(
            self.sidebar,
            text="Delete Selected",
            height=38,
            fg_color="#34445D",
            hover_color="#455A78",
            command=self.delete_process
        ).pack(padx=18, pady=6, fill="x")

        ctk.CTkButton(
            self.sidebar,
            text="Clear All",
            height=38,
            fg_color="#8B303D",
            hover_color="#A83B4B",
            command=self.clear_processes
        ).pack(padx=18, pady=6, fill="x")

        ctk.CTkFrame(
            self.sidebar, height=2, fg_color="#263750"
        ).pack(fill="x", padx=18, pady=22)

        ctk.CTkLabel(
            self.sidebar,
            text="SCHEDULING ALGORITHM",
            font=("Arial", 14, "bold"),
            text_color=MUTED
        ).pack(padx=20, anchor="w", pady=10)

        self.algorithm = ctk.CTkOptionMenu(
            self.sidebar,
            values=["FCFS", "SJN", "Round Robin"],
            height=42,
            corner_radius=10,
            fg_color="#263D5C",
            button_color=BLUE
        )
        self.algorithm.pack(padx=18, pady=7, fill="x")

        self.quantum_entry = ctk.CTkEntry(
            self.sidebar,
            height=42,
            placeholder_text="Time Quantum",
            corner_radius=10
        )
        self.quantum_entry.pack(padx=18, pady=7, fill="x")

        ctk.CTkButton(
            self.sidebar,
            text="▶ Run Algorithm",
            height=45,
            font=("Arial", 14, "bold"),
            command=self.run_selected
        ).pack(padx=18, pady=(15, 8), fill="x")

        ctk.CTkButton(
            self.sidebar,
            text="Compare All Algorithms",
            height=45,
            fg_color=GREEN,
            hover_color="#117A65",
            font=("Arial", 13, "bold"),
            command=self.compare_all
        ).pack(padx=18, pady=7, fill="x")

        ctk.CTkLabel(
            self.sidebar,
            text="CPU Scheduling Simulator\nAdvanced Edition",
            font=("Arial", 11),
            text_color=MUTED
        ).pack(side="bottom", pady=25)

    def create_dashboard(self):

        self.main_area = ctk.CTkFrame(
            self, fg_color=BG, corner_radius=15
        )
        self.main_area.grid(
            row=0, column=1, sticky="nsew", padx=(6, 12), pady=12
        )

        self.main_area.grid_columnconfigure(0, weight=1)
        self.main_area.grid_columnconfigure(1, weight=1)
        self.main_area.grid_rowconfigure(2, weight=1)
        self.main_area.grid_rowconfigure(3, weight=1)

        header = ctk.CTkFrame(
            self.main_area, fg_color=PANEL, corner_radius=15
        )
        header.grid(
            row=0, column=0, columnspan=2,
            sticky="ew", padx=8, pady=8
        )

        ctk.CTkLabel(
            header,
            text="Scheduling Dashboard",
            font=("Arial", 28, "bold"),
            text_color=TEXT
        ).pack(side="left", padx=22, pady=20)

        ctk.CTkLabel(
            header,
            text="SYSTEM STATUS: READY",
            font=("Arial", 12, "bold"),
            text_color="#2ECC71"
        ).pack(side="right", padx=22)

        self.create_statistics()

        self.create_tables()

        self.create_gantt()

    def create_statistics(self):

        stats_frame = ctk.CTkFrame(
            self.main_area, fg_color=BG
        )
        stats_frame.grid(
            row=1, column=0, columnspan=2,
            sticky="ew", padx=5, pady=8
        )

        for i in range(4):
            stats_frame.grid_columnconfigure(i, weight=1)

        self.stat_values = []

        stats = [
            ("TOTAL PROCESSES", "0", BLUE),
            ("TOTAL BURST TIME", "0", GREEN),
            ("AVG WAITING TIME", "--", "#E67E22"),
            ("AVG TURNAROUND", "--", "#9B59B6")
        ]

        for i, (title, value, color) in enumerate(stats):

            card = ctk.CTkFrame(
                stats_frame,
                fg_color=CARD,
                corner_radius=15,
                height=110
            )
            card.grid(
                row=0, column=i, padx=5, pady=5, sticky="ew"
            )
            card.grid_propagate(False)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 11, "bold"),
                text_color=MUTED
            ).pack(pady=(17, 5))

            value_label = ctk.CTkLabel(
                card,
                text=value,
                font=("Arial", 25, "bold"),
                text_color=color
            )
            value_label.pack()

            self.stat_values.append(value_label)

    def create_tables(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="#17243A",
            foreground="white",
            fieldbackground="#17243A",
            rowheight=32,
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#263D5C",
            foreground="white",
            font=("Arial", 10, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", "#3478F6")],
            foreground=[("selected", "white")]
        )

        process_frame = ctk.CTkFrame(
            self.main_area, fg_color=PANEL, corner_radius=15
        )
        process_frame.grid(
            row=2, column=0, sticky="nsew", padx=8, pady=8
        )

        ctk.CTkLabel(
            process_frame,
            text="Process Management",
            font=("Arial", 17, "bold"),
            text_color=TEXT
        ).pack(pady=12)

        self.process_table = ttk.Treeview(
            process_frame,
            columns=("PID", "Arrival", "Burst"),
            show="headings"
        )

        for col, heading in [
            ("PID", "Process ID"),
            ("Arrival", "Arrival Time"),
            ("Burst", "Burst Time")
        ]:
            self.process_table.heading(col, text=heading)
            self.process_table.column(
                col, anchor="center", width=110
            )

        self.process_table.pack(
            fill="both", expand=True, padx=12, pady=10
        )

        result_frame = ctk.CTkFrame(
            self.main_area, fg_color=PANEL, corner_radius=15
        )
        result_frame.grid(
            row=2, column=1, sticky="nsew", padx=8, pady=8
        )

        ctk.CTkLabel(
            result_frame,
            text="Execution Results",
            font=("Arial", 17, "bold"),
            text_color=TEXT
        ).pack(pady=12)

        self.result_table = ttk.Treeview(
            result_frame,
            columns=("PID", "Completion", "Turnaround", "Waiting"),
            show="headings"
        )

        headings = {
            "PID": "Process",
            "Completion": "Completion",
            "Turnaround": "Turnaround",
            "Waiting": "Waiting"
        }

        for col, heading in headings.items():
            self.result_table.heading(col, text=heading)
            self.result_table.column(
                col, anchor="center", width=105
            )

        self.result_table.pack(
            fill="both", expand=True, padx=12, pady=10
        )

    def create_gantt(self):

        gantt_frame = ctk.CTkFrame(
            self.main_area, fg_color=PANEL, corner_radius=15
        )
        gantt_frame.grid(
            row=3, column=0, columnspan=2,
            sticky="nsew", padx=8, pady=8
        )

        ctk.CTkLabel(
            gantt_frame,
            text="CPU Execution Timeline | Gantt Chart",
            font=("Arial", 18, "bold"),
            text_color=TEXT
        ).pack(pady=10)

        self.figure = Figure(
            figsize=(9, 2.5),
            dpi=100,
            facecolor=PANEL
        )

        self.axes = self.figure.add_subplot(111)
        self.axes.set_facecolor(PANEL)

        self.canvas = FigureCanvasTkAgg(
            self.figure, master=gantt_frame
        )

        self.canvas.get_tk_widget().pack(
            fill="both", expand=True, padx=15, pady=5
        )

        self.axes.text(
            0.5, 0.5,
            "Run an algorithm to display the Gantt Chart",
            ha="center",
            va="center",
            color="white",
            transform=self.axes.transAxes
        )

        self.axes.set_axis_off()
        self.canvas.draw()

    def update_statistics(self, avg_wait="--", avg_turn="--"):

        self.stat_values[0].configure(
            text=str(len(self.processes))
        )

        total_burst = sum(
            p["burst"] for p in self.processes
        )

        self.stat_values[1].configure(
            text=str(total_burst)
        )

        self.stat_values[2].configure(text=str(avg_wait))
        self.stat_values[3].configure(text=str(avg_turn))

    def add_process(self):

        try:
            arrival = int(self.arrival_entry.get())
            burst = int(self.burst_entry.get())

            if arrival < 0 or burst <= 0:
                raise ValueError

            pid = f"P{self.process_number}"

            process = {
                "pid": pid,
                "arrival": arrival,
                "burst": burst
            }

            self.processes.append(process)
            self.process_number += 1

            self.process_table.insert(
                "", "end",
                values=(pid, arrival, burst)
            )

            self.arrival_entry.delete(0, "end")
            self.burst_entry.delete(0, "end")

            self.update_statistics()

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Enter valid arrival and burst times."
            )

    def delete_process(self):

        selected = self.process_table.selection()

        if not selected:
            messagebox.showwarning(
                "Warning", "Select a process first."
            )
            return

        for item in selected:

            pid = self.process_table.item(
                item, "values"
            )[0]

            self.processes = [
                p for p in self.processes
                if p["pid"] != pid
            ]

            self.process_table.delete(item)

        self.update_statistics()

    def clear_processes(self):

        self.processes.clear()
        self.process_number = 1

        for item in self.process_table.get_children():
            self.process_table.delete(item)

        for item in self.result_table.get_children():
            self.result_table.delete(item)

        self.update_statistics()

        self.axes.clear()
        self.axes.set_axis_off()
        self.canvas.draw()

    def run_algorithm(self, name):

        if not self.processes:
            raise ValueError("Add at least one process.")

        process_copy = [
            p.copy() for p in self.processes
        ]

        if name == "FCFS":
            return fcfs(process_copy)

        if name == "SJN":
            return sjn(process_copy)

        try:
            quantum = int(self.quantum_entry.get())
        except ValueError:
            raise ValueError(
                "Enter a valid Time Quantum for Round Robin."
            )

        if quantum <= 0:
            raise ValueError(
                "Quantum must be greater than zero."
            )

        return round_robin(process_copy, quantum)

    def run_selected(self):

        try:
            name = self.algorithm.get()

            results, gantt = self.run_algorithm(name)

            self.display_results(name, results, gantt)

        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def display_results(self, name, results, gantt):

        for item in self.result_table.get_children():
            self.result_table.delete(item)

        for p in results:

            self.result_table.insert(
                "", "end",
                values=(
                    p["pid"],
                    p["completion"],
                    p["turnaround"],
                    p["waiting"]
                )
            )

        avg_waiting = sum(
            p["waiting"] for p in results
        ) / len(results)

        avg_turnaround = sum(
            p["turnaround"] for p in results
        ) / len(results)

        self.update_statistics(
            f"{avg_waiting:.2f}",
            f"{avg_turnaround:.2f}"
        )

        self.draw_gantt(gantt)

    def draw_gantt(self, gantt):

        self.axes.clear()
        self.axes.set_facecolor(PANEL)

        palette = [
            "#3498DB", "#E67E22", "#2ECC71",
            "#9B59B6", "#E74C3C", "#1ABC9C"
        ]

        colors = {}

        for name, start, end in gantt:

            if name not in colors:
                colors[name] = (
                    "#777777" if name == "Idle"
                    else palette[len(colors) % len(palette)]
                )

            self.axes.add_patch(
                Rectangle(
                    (start, 0),
                    end - start,
                    1,
                    facecolor=colors[name],
                    edgecolor="white",
                    linewidth=1
                )
            )

            self.axes.text(
                (start + end) / 2,
                0.5,
                name,
                ha="center",
                va="center",
                color="white",
                fontsize=9,
                fontweight="bold"
            )

            self.axes.text(
                start, -0.15, str(start),
                ha="center",
                va="top",
                color="white"
            )

        if gantt:

            last_time = gantt[-1][2]

            self.axes.text(
                last_time, -0.15, str(last_time),
                ha="center",
                va="top",
                color="white"
            )

            self.axes.set_xlim(
                0, max(last_time, 1) + 1
            )

        self.axes.set_ylim(-0.35, 1.2)
        self.axes.set_yticks([])
        self.axes.set_xlabel(
            "Execution Time", color="white"
        )
        self.axes.set_title(
            "CPU Process Execution",
            color="white",
            fontsize=12
        )

        self.axes.tick_params(
            axis="x", colors="white"
        )

        for spine in self.axes.spines.values():
            spine.set_color("#52647D")

        self.figure.tight_layout()
        self.canvas.draw()

    def compare_all(self):

        try:
            comparisons = []

            for name in ["FCFS", "SJN", "Round Robin"]:

                results, gantt = self.run_algorithm(name)

                waiting = sum(
                    p["waiting"] for p in results
                ) / len(results)

                turnaround = sum(
                    p["turnaround"] for p in results
                ) / len(results)

                comparisons.append(
                    (name, waiting, turnaround)
                )

            self.show_comparison(comparisons)

        except ValueError as error:
            messagebox.showerror("Error", str(error))

    def show_comparison(self, comparisons):

        window = ctk.CTkToplevel(self)
        window.title("Algorithm Performance Comparison")
        window.geometry("850x600")
        window.configure(fg_color=BG)

        ctk.CTkLabel(
            window,
            text="Algorithm Performance Comparison",
            font=("Arial", 23, "bold"),
            text_color=TEXT
        ).pack(pady=20)

        best = min(comparisons, key=lambda x: x[1])

        ctk.CTkLabel(
            window,
            text=f"Best Average Waiting Time: {best[0]}",
            font=("Arial", 16, "bold"),
            text_color="#2ECC71"
        ).pack(pady=8)

        fig = Figure(
            figsize=(8, 4),
            dpi=100,
            facecolor=PANEL
        )

        ax = fig.add_subplot(111)
        ax.set_facecolor(PANEL)

        names = [x[0] for x in comparisons]
        waiting = [x[1] for x in comparisons]
        turnaround = [x[2] for x in comparisons]

        positions = list(range(len(names)))
        width = 0.35

        ax.bar(
            [p - width / 2 for p in positions],
            waiting,
            width,
            label="Average Waiting",
            color="#3498DB"
        )

        ax.bar(
            [p + width / 2 for p in positions],
            turnaround,
            width,
            label="Average Turnaround",
            color="#E67E22"
        )

        ax.set_xticks(positions)
        ax.set_xticklabels(names, color="white")
        ax.set_ylabel("Time Units", color="white")
        ax.set_title(
            "Algorithm Performance",
            color="white"
        )

        ax.tick_params(colors="white")
        ax.legend()

        for spine in ax.spines.values():
            spine.set_color("#52647D")

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(
            fig, master=window
        )

        canvas.get_tk_widget().pack(
            fill="both", expand=True, padx=15, pady=10
        )

        canvas.draw()


if __name__ == "__main__":

    app = SchedulerApp()
    app.mainloop()
